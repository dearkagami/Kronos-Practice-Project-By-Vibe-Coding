# Kronos：金融市场语言的基础模型

Kronos 是一个面向金融 K 线预测的开源基础模型，在超过 45 个全球交易所的数据上训练而成。它采用两阶段框架：专用分词器将 OHLCV 数据量化为离散 token，然后由自回归 Transformer 预测未来价格走势。

## 项目结构

```
Kronos/
├── back/                     # Python 后端
│   ├── model/                # 核心模型 (Kronos, KronosTokenizer, KronosPredictor)
│   ├── api_server.py         # Flask API 服务
│   ├── finetune/             # 微调流程 (基于 Qlib)
│   ├── finetune_csv/         # 微调流程 (基于 CSV)
│   └── tests/                # 回归测试
├── front/                    # Vue 3 前端
│   └── src/
│       ├── views/            # 页面视图
│       └── components/       # UI 组件
├── data/                     # 股票数据缓存 (CSV 文件)
├── Kronos-Tokenizer-base/    # 预训练分词器权重
├── Kronos-small/             # 预训练模型权重 (2470 万参数)
├── Kronos-base/              # 预训练模型权重 (1.02 亿参数)
└── requirements.txt          # Python 依赖
```

## 环境要求

- **Python** 3.10+
- **Node.js** 20.19+ 或 22.12+
- **Git LFS**（用于从 Hugging Face 下载模型权重）

## 快速开始

### 1. 克隆仓库并安装依赖

```bash
# 克隆仓库
git clone https://github.com/dearkagami/Kronos-Practice-Project-By-Vibe-Coding.git
cd Kronos

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate   # Linux / macOS
# .venv\Scripts\activate    # Windows

# 安装 Python 依赖
pip install -r requirements.txt
```

### 2. 下载预训练模型

从 Hugging Face 下载模型权重，放置到项目根目录：

```bash
# 下载分词器
huggingface-cli download NeoQuasar/Kronos-Tokenizer-base --local-dir Kronos-Tokenizer-base

# 下载模型（二选一，也可都下载）
huggingface-cli download NeoQuasar/Kronos-small --local-dir Kronos-small
huggingface-cli download NeoQuasar/Kronos-base --local-dir Kronos-base
```

下载后请确认文件结构：

```
Kronos-Tokenizer-base/
├── config.json
└── model.safetensors

Kronos-small/
├── config.json
└── model.safetensors
```

### 3. 启动后端 API

```bash
cd back
python api_server.py
```

API 服务运行在 **http://localhost:5000**。提供的接口：

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/models` | GET | 查看可用模型列表 |
| `/api/stock/search?code=XXXXXX` | GET | 按 6 位代码搜索股票 |
| `/api/predict` | POST | 生成预测结果 |

### 4. 启动前端

新开一个终端：

```bash
cd front
npm install
npm run dev
```

前端运行在 **http://localhost:5173**。在浏览器中打开该地址。

### 5. 进行预测

1. 浏览器打开 http://localhost:5173
2. 输入 6 位 A 股代码（例如 `300418`、`601857`、`002050`）
3. 调整回看窗口和预测天数
4. 点击 **Start Prediction**

后端会先检查 `data/` 目录是否有缓存的 CSV 数据。如果没有，会自动通过 akshare 下载股票数据。

## 直接调用 API

无需前端也可直接调用预测接口：

```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "stock_code": "300418",
    "model_size": "small",
    "lookback": 200,
    "pred_len": 20,
    "T": 1.0,
    "top_p": 0.9,
    "sample_count": 1
  }'
```

## Python SDK 用法

```python
from model import Kronos, KronosTokenizer, KronosPredictor
import pandas as pd

# 加载模型和分词器
tokenizer = KronosTokenizer.from_pretrained("Kronos-Tokenizer-base")
model = Kronos.from_pretrained("Kronos-small")

# 创建预测器
predictor = KronosPredictor(model, tokenizer, max_context=512)

# 加载数据
df = pd.read_csv("data/300418_20260430.csv")
df['timestamps'] = pd.to_datetime(df['timestamps'])

lookback, pred_len = 200, 20
x_df = df.iloc[-lookback:][['open', 'high', 'low', 'close', 'volume', 'amount']]
x_ts = df.iloc[-lookback:]['timestamps']

# 生成预测
pred_df = predictor.predict(
    df=x_df,
    x_timestamp=x_ts,
    y_timestamp=pd.Series(range(pred_len)),
    pred_len=pred_len,
    T=1.0,
    top_p=0.9,
    sample_count=1,
)
print(pred_df.head())
```

## 微调

微调流程位于 `back/finetune/`（基于 Qlib，适用于 A 股数据）和 `back/finetune_csv/`（基于 CSV，适用于自定义数据）。详细文档请参考 [Kronos 官方仓库](https://github.com/shiyu-coder/Kronos)。

## 引用

如果您在研究中使用了 Kronos：

```
@misc{shi2025kronos,
      title={Kronos: A Foundation Model for the Language of Financial Markets},
      author={Yu Shi and Zongliang Fu and Shuo Chen and Bohan Zhao and Wei Xu and Changshui Zhang and Jian Li},
      year={2025},
      eprint={2508.02739},
      archivePrefix={arXiv},
      primaryClass={q-fin.ST},
      url={https://arxiv.org/abs/2508.02739},
}
```

## 许可证

本项目基于 [MIT License](./LICENSE) 开源。
