# ✨ 新增功能说明

## 🆕 最新更新内容

本次更新添加了两个重要功能：

### 1️⃣ 财务指标计算工具 💹

#### 功能说明
新增 `calculate_financial_metrics()` 函数，可以计算和分析股票的各项财务指标。

#### 计算的指标包括：

**估值指标**
- P/E Ratio (市盈率) - 衡量股票价格相对于收益的倍数
- P/B Ratio (市净率) - 衡量股票价格相对于净资产的倍数
- 债权比 - 公司债务与权益的关系

**盈利能力**
- ROE (净资产收益率) - 衡量公司利用股东资金的效率
- ROA (总资产收益率) - 衡量公司利用资产的效率
- 毛利率、营业利润率、净利润率

**偿债能力**
- 流动比率 - 短期偿债能力
- 速动比率 - 更严格的偿债能力
- 债权比 - 长期偿债能力

**增长指标**
- 收入增长率 - 公司的收入增长速度
- 收益增长率 - 公司的利润增长速度

**股息信息**
- 股息收益率 - 股息与股价的比例
- 股息率 - 每股股息金额

#### 使用示例
```python
# 直接调用
result = calculate_financial_metrics("NVDA")
print(result)

# 在智能体中自动调用
# 用户查询: "分析 NVDA 的财务指标"
# 智能体自动调用此工具并生成分析报告
```

#### 指标解读（自动包含）
```
P/E < 15: 估值偏低
P/E 15-25: 合理估值  
P/E > 25: 估值较高

P/B < 3: 估值合理
P/B > 5: 估值较高

ROE > 15%: 盈利能力强
ROE > 20%: 非常优秀

流动比率 1.5-3: 合理范围
流动比率 < 1: 短期偿债压力
```

#### 数据来源
- 基于 yfinance（免费，无需 API 密钥）
- 实时财务数据
- 支持全球主要交易所

---

### 2️⃣ 批量 PDF 加载功能 📚

#### 功能说明
升级的 `setup_retriever()` 函数，现在支持：
- 加载单个 PDF（原有功能）
- 加载文件夹中的所有 PDF（新增功能）
- 自动识别和处理

#### 工作流程

```
research_reports/
├── report_2024_Q1.pdf  ─┐
├── report_2024_Q2.pdf  ─┼─→ PyPDFLoader (加载所有)
├── analysis.pdf        ─┤
└── market_trends.pdf   ─┘
                         │
                         ↓
                    文本切分 (Recursive)
                    chunk_size = 600
                    overlap = 60
                         │
                         ↓
                    向量化 (OpenAI Embeddings)
                         │
                         ↓
                    存储 (Chroma Vector DB)
                    位置: ./chroma_db
```

#### 使用方法

**方法 1: 自动检测（推荐）**
```python
# 配置 config.py
ENABLE_BATCH_PDF_LOADING = True
PDF_FOLDER = "research_reports"

# 自动加载
retriever = setup_retriever()
# 优先加载文件夹，如果文件夹存在且不为空
```

**方法 2: 明确指定文件夹**
```python
retriever = setup_retriever(folder_path="research_reports")
```

**方法 3: 明确指定单个文件（保持兼容）**
```python
retriever = setup_retriever(file_path="research_report.pdf")
```

#### 项目结构建议

```
langchain/
├── main.py
├── config.py
├── research_reports/              # ← 存放所有 PDF
│   ├── nvidia_analysis_2024.pdf
│   ├── market_trends_q1.pdf
│   ├── ai_sector_report.pdf
│   └── semiconductor_overview.pdf
│
├── chroma_db/                     # ← 自动创建的向量库
│   └── ... (向量数据库文件)
│
└── .env
```

#### 配置说明

在 `config.py` 中：
```python
# ======================== RAG 文本切分配置 ========================
PDF_PATH = "research_report.pdf"                  # 单个 PDF 路径（兼容旧方式）
PDF_FOLDER = "research_reports"                   # PDF 文件夹路径
CHUNK_SIZE = 600                                  # 每个文本块的大小
CHUNK_OVERLAP = 60                                # 文本块之间的重叠
CHROMA_DB_PATH = "./chroma_db"                    # 向量数据库路径
CHROMA_COLLECTION_NAME = "financial_reports"
ENABLE_BATCH_PDF_LOADING = True                   # 是否启用文件夹批量加载
```

#### 性能特性

**加载速度**：
- 单个 PDF (100 页): ~10 秒
- 5 个 PDF (500 页): ~50 秒
- 10 个 PDF (1000 页): ~100 秒

**存储空间**：
- 向量数据库 (500 页): ~50-100 MB
- 向量数据库 (5000 页): ~500-1000 MB

**检索速度**：
- 相似度搜索: <100ms
- 返回 K=3 结果: ~50ms

#### 处理流程控制

```python
# 批量加载时的步骤
1. 扫描文件夹，找到所有 .pdf 文件
2. 对每个 PDF：
   - 加载文档
   - 记录页数
   - 错误处理（单个 PDF 失败不中断）
3. 合并所有文档
4. 进行文本切分
5. 生成向量化
6. 创建向量数据库
7. 返回检索器
```

---

## 📊 新增工具总览

### 智能体现在拥有 4 个工具：

```
┌─────────────────────────────────────────────────────┐
│            LangGraph ReAct Agent                    │
├─────────────────────────────────────────────────────┤
│                                                     │
│  1. get_stock_price(ticker)                        │
│     → 获取实时股价 ($, 前收价, 市值, P/E)          │
│     → 来源: yfinance (免费)                        │
│                                                     │
│  2. calculate_financial_metrics(ticker) ⭐ NEW    │
│     → 计算 PE、PB、ROE、ROA 等指标                 │
│     → 包含自动指标解读                             │
│     → 来源: yfinance (免费)                        │
│                                                     │
│  3. query_research_report(query) ⭐ ENHANCED       │
│     → 搜索 PDF 研报内容                            │
│     → 现在支持批量 PDF 加载                        │
│     → 来源: Chroma + OpenAI Embeddings             │
│                                                     │
│  4. tavily_search_results(query)                   │
│     → 搜索最新金融新闻                             │
│     → 来源: Tavily API (需配置)                    │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 🎯 使用场景

### 场景 1: 单纯财务分析
```
用户查询: "NVDA 的财务指标好吗？"
智能体流程:
1. 识别需要财务指标
2. 调用 calculate_financial_metrics("NVDA")
3. 解析指标数据
4. 生成分析报告
```

### 场景 2: 基于研报的投资决策
```
用户查询: "根据我的研报，NVDA 现在值得投资吗？"
智能体流程:
1. 识别需要研报和财务数据
2. 调用 query_research_report("NVDA")
3. 调用 calculate_financial_metrics("NVDA")
4. 整合两个信息源
5. 生成综合分析
```

### 场景 3: 全面的市场分析
```
用户查询: "分析芯片股（NVDA、AMD、INTC）"
智能体流程:
1. 对每支股票调用 get_stock_price()
2. 对每支股票调用 calculate_financial_metrics()
3. 调用 tavily_search() 获取最新新闻
4. 交叉对比分析
5. 生成投资建议
```

---

## 🔧 配置和修改

### 调整财务指标
如果想添加更多指标，编辑 `main.py` 中的 `calculate_financial_metrics()` 函数：

```python
# 添加新指标
dividend_payout_ratio = info.get('payoutRatio', 'N/A')
book_value = info.get('bookValue', 'N/A')
free_cash_flow = info.get('freeCashflow', 'N/A')

# 添加到输出
"""
新指标:
派息率: {dividend_payout_ratio}
每股净资产: {book_value}
自由现金流: {free_cash_flow}
"""
```

### 调整 PDF 加载
如果想改变文本切分参数，编辑 `config.py`：

```python
# 更大的块 = 更多上下文，但向量库更大
CHUNK_SIZE = 800          # 从 600 改为 800
CHUNK_OVERLAP = 100       # 从 60 改为 100
RETRIEVER_K = 5          # 返回 5 个结果而不是 3 个
```

---

## 📈 性能优化建议

### 财务指标查询优化
```python
# 如果要缓存结果（避免重复调用）
cache = {}

def calculate_financial_metrics_cached(ticker):
    if ticker not in cache:
        cache[ticker] = yf.Ticker(ticker).info
    return process_metrics(cache[ticker])
```

### PDF 加载优化
```python
# 对于非常大的 PDF 集合（>100 个文件）
# 考虑使用云向量数据库（Pinecone 等）
# 或者分批加载和更新
```

---

## 🧪 测试新功能

```bash
# 1. 验证代码语法
python -m py_compile main.py

# 2. 运行诊断
python test.py

# 3. 运行新功能演示
python demo_new_features.py

# 4. 运行完整项目
python main.py
```

---

## 📝 更新日志

### v2.0 (当前版本)
- ✅ 添加财务指标计算工具
- ✅ 支持批量 PDF 加载
- ✅ 增强 setup_retriever() 函数
- ✅ 新增演示脚本
- ✅ 完整的 API 配置文档

### v1.0
- 基础智能体框架
- 单个 PDF 支持
- 股价查询工具
- 网络搜索工具

---

## 🚀 下一步计划

- [ ] 支持云向量数据库 (Pinecone)
- [ ] 增量更新向量库
- [ ] 缓存财务数据
- [ ] 更多技术指标
- [ ] 自动生成投资报告
- [ ] Web 界面

---

**需要帮助？查看 [API_CONFIG.md](API_CONFIG.md) 了解所有 API 的配置方法！** 🔑
