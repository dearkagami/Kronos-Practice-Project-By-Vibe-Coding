"""
Kronos API Server — Flask backend for the Vue frontend.
Provides prediction, model listing, and stock validation endpoints.
"""
import sys
import os
import json
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS

BACK_DIR = Path(__file__).parent
sys.path.insert(0, str(BACK_DIR))

from model import Kronos, KronosTokenizer, KronosPredictor

app = Flask(__name__)
CORS(app)

# Paths
ROOT = BACK_DIR.parent
MODEL_PATHS = {
    "small": str(ROOT / "Kronos-small"),
    "base": str(ROOT / "Kronos-base"),
}
TOKENIZER_PATH = str(ROOT / "Kronos-Tokenizer-base")
DATA_DIR = ROOT / "data"

# Lazy-loaded models
_tokenizer = None
_models = {}


def get_tokenizer():
    global _tokenizer
    if _tokenizer is None:
        _tokenizer = KronosTokenizer.from_pretrained(TOKENIZER_PATH)
        _tokenizer.eval()
    return _tokenizer


def get_model(size="small"):
    if size not in _models:
        path = MODEL_PATHS.get(size)
        if not path or not os.path.exists(path):
            return None
        model = Kronos.from_pretrained(path)
        model.eval()
        _models[size] = model
    return _models[size]


def get_predictor(size="small"):
    tokenizer = get_tokenizer()
    model = get_model(size)
    if model is None:
        return None
    return KronosPredictor(model, tokenizer, device="cpu", max_context=512)


def load_local_csv(stock_code):
    """Try to load stock data from local CSV cache. Skip cache if older than 2 days."""
    if not DATA_DIR.exists():
        return None
    import glob
    today = datetime.now().date()
    pattern = str(DATA_DIR / f"{stock_code}_*.csv")
    files = sorted(glob.glob(pattern), key=os.path.getmtime, reverse=True)
    for f in files:
        # Check cache freshness from filename date
        basename = os.path.basename(f)
        parts = basename.replace('.csv', '').split('_')
        if len(parts) >= 2:
            try:
                file_date = datetime.strptime(parts[-1], '%Y%m%d').date()
                if (today - file_date).days > 2:
                    continue
            except ValueError:
                pass
        try:
            df = pd.read_csv(f)
            col_map = {
                '日期': 'timestamps', 'date': 'timestamps',
                '开盘': 'open', '收盘': 'close', '最高': 'high', '最低': 'low',
                '成交量': 'volume', '成交额': 'amount',
            }
            df = df.rename(columns=col_map)
            if 'timestamps' not in df.columns:
                continue
            df['timestamps'] = pd.to_datetime(df['timestamps'])
            df = df.sort_values('timestamps').reset_index(drop=True)
            for col in ['open', 'high', 'low', 'close']:
                if col not in df.columns:
                    break
            else:
                if 'volume' not in df.columns:
                    df['volume'] = 0
                if 'amount' not in df.columns:
                    df['amount'] = 0
                return df
        except Exception:
            continue
    return None


# ---------- API Endpoints ----------

@app.route("/api/models", methods=["GET"])
def list_models():
    available = []
    for name, path in MODEL_PATHS.items():
        available.append({
            "name": f"Kronos-{name}",
            "size": name,
            "params": "24.7M" if name == "small" else "102.3M",
            "available": os.path.exists(path),
        })
    return jsonify({"models": available})


def download_and_cache_stock(code):
    """Download A-share stock data from free public sources. Returns (df, name, source_label)."""
    import akshare as ak
    symbol = 'sz' + code if code.startswith(('0', '3')) else 'sh' + code

    # A-Share free data sources, tried in priority order.
    sources = [
        ("腾讯证券", lambda: ak.stock_zh_a_hist_tx(symbol=symbol, start_date='20200101', end_date='20501231')),
        ("新浪财经", lambda: ak.stock_zh_a_daily(symbol=symbol, adjust="qfq")),
        ("网易财经", lambda: ak.stock_zh_a_hist_163(symbol=code)),
    ]

    import time as _time
    source_used = None
    for name, source_func in sources:
        try:
            df = source_func()
            if df is not None and len(df) > 0:
                source_used = name
                break
        except Exception:
            _time.sleep(0.3)
            continue
    else:
        return None, "", None

    # Standardize columns
    col_map = {
        '日期': 'date', '开盘': 'open', '收盘': 'close', '最高': 'high', '最低': 'low',
        '成交量': 'volume', '成交额': 'amount',
    }
    df = df.rename(columns=col_map)
    if 'date' not in df.columns:
        return None, "", None
    if 'volume' not in df.columns:
        df['volume'] = 0
    if 'amount' not in df.columns:
        df['amount'] = 0

    # Save to local cache
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    today_str = datetime.now().strftime("%Y%m%d")
    cache_path = DATA_DIR / f"{code}_{today_str}.csv"
    df.to_csv(cache_path, index=False, encoding="utf-8-sig")

    # Get stock name from 东方财富
    stock_name = code
    try:
        info = ak.stock_individual_info_em(symbol=code)
        if info is not None and len(info) > 0:
            name_row = info[info['item'] == '股票简称']
            if len(name_row) > 0:
                stock_name = str(name_row['value'].values[0])
    except Exception:
        pass

    print(f"  [数据] {code} {stock_name} ← {source_used}")
    return df, stock_name, source_used


@app.route("/api/stock/search", methods=["GET"])
def search_stock():
    code = request.args.get("code", "").strip()
    if not code or len(code) != 6 or not code.isdigit():
        return jsonify({"found": False, "name": "", "code": code})

    # Check local cache first
    df = load_local_csv(code)
    if df is not None:
        return jsonify({"found": True, "name": code, "code": code, "rows": len(df)})

    # Download from free A-share sources
    df, name, source = download_and_cache_stock(code)
    if df is not None:
        return jsonify({"found": True, "name": name, "code": code, "rows": len(df), "source": source})

    return jsonify({"found": False, "name": "", "code": code})


@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON body"}), 400

    stock_code = data.get("stock_code", "").strip()
    model_size = data.get("model_size", "small")
    lookback = int(data.get("lookback", 200))
    pred_len = int(data.get("pred_len", 20))
    T = float(data.get("T", 1.0))
    top_p = float(data.get("top_p", 0.9))
    sample_count = int(data.get("sample_count", 1))

    if not stock_code:
        return jsonify({"error": "stock_code is required"}), 400

    # Load data — try local cache first, then download from free sources
    df = load_local_csv(stock_code)
    data_source = "cache"
    if df is None:
        df_raw, _, source = download_and_cache_stock(stock_code)
        data_source = source or "unknown"
        if df_raw is not None:
            df = load_local_csv(stock_code)
    if df is None:
        return jsonify({"error": f"No data found for stock {stock_code}"}), 404

    # Clamp lookback
    lookback = min(lookback, len(df) - pred_len - 10)
    if lookback < 30:
        return jsonify({"error": "Not enough data points"}), 400

    # Prepare inputs
    x_df = df.iloc[-lookback:][['open', 'high', 'low', 'close', 'volume', 'amount']].copy()
    x_ts = df.iloc[-lookback:]['timestamps']

    last_date = df['timestamps'].iloc[-1]
    future_dates = []
    d = last_date + timedelta(days=1)
    while len(future_dates) < pred_len:
        if d.weekday() < 5:
            future_dates.append(d)
        d += timedelta(days=1)

    # Get predictor
    predictor = get_predictor(model_size)
    if predictor is None:
        return jsonify({"error": f"Model '{model_size}' not available"}), 500

    # Predict
    try:
        pred_df = predictor.predict(
            df=x_df,
            x_timestamp=x_ts,
            y_timestamp=pd.Series(future_dates),
            pred_len=pred_len,
            T=T,
            top_p=top_p,
            top_k=0,
            sample_count=sample_count,
            verbose=False,
        )
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

    # Build response
    prediction = []
    for i, (_, row) in enumerate(pred_df.iterrows()):
        prediction.append({
            "date": future_dates[i].strftime("%Y-%m-%d"),
            "open": round(float(row['open']), 2),
            "high": round(float(row['high']), 2),
            "low": round(float(row['low']), 2),
            "close": round(float(row['close']), 2),
            "volume": round(float(row.get('volume', 0))),
        })

    last_close = float(df['close'].iloc[-1])
    pred_avg_close = sum(p['close'] for p in prediction) / len(prediction)
    change_pct = round((pred_avg_close - last_close) / last_close * 100, 2)

    stats = {
        "pred_high": round(max(p['high'] for p in prediction), 2),
        "pred_low": round(min(p['low'] for p in prediction), 2),
        "pred_avg_close": round(pred_avg_close, 2),
        "last_close": round(last_close, 2),
        "change_pct": change_pct,
    }

    return jsonify({
        "stock_code": stock_code,
        "stock_name": stock_code,
        "source": data_source,
        "prediction": prediction,
        "stats": stats,
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    print("Starting Kronos API Server on http://localhost:5000")
    app.run(debug=False, host="0.0.0.0", port=5000)
