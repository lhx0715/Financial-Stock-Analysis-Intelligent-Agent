# 🔑 API 配置完全指南

## 📋 项目中使用的所有 API 及其配置方法

本项目集成了 5 个外部 API。以下是每个 API 的详细配置步骤。

---

## 1️⃣ OpenAI API（必需）

**用途**：驱动 LLM 模型和向量化

### 配置步骤：

**Step 1: 注册 OpenAI 账号**
- 访问：https://platform.openai.com
- 点击 "Sign up" 注册账号
- 或使用现有 Google/Microsoft 账号登录

**Step 2: 获取 API 密钥**
```
1. 登录 https://platform.openai.com/account/api-keys
2. 点击 "Create new secret key"
3. 复制生成的密钥（只显示一次）
```

**Step 3: 添加到 .env 文件**
```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx
```

### 定价：
- **GPT-3.5 Turbo**: $0.0005 / 1K input tokens, $0.0015 / 1K output tokens
- **GPT-4**: $0.03 / 1K input tokens, $0.06 / 1K output tokens
- **Embeddings**: $0.0001 / 1K tokens

### 在项目中的使用位置：
```python
# main.py
def initialize_model():
    llm = ChatOpenAI(
        model=config.MODEL_NAME,
        api_key=config.OPENAI_API_KEY,  # ← 这里
        temperature=config.MODEL_TEMPERATURE
    )

def setup_retriever(...):
    embeddings = OpenAIEmbeddings(
        api_key=config.OPENAI_API_KEY  # ← 还有这里
    )
```

### 检查配置：
```bash
python test.py  # 第一个测试就是检查 OpenAI 连接
```

---

## 2️⃣ LangSmith API（可选，强烈推荐）

**用途**：追踪和调试所有 AI 调用过程

### 配置步骤：

**Step 1: 创建 LangSmith 账号**
- 访问：https://smith.langchain.com
- 点击 "Sign up"
- 使用 Google 或 GitHub 账号登录

**Step 2: 创建 API 密钥**
```
1. 登录 https://smith.langchain.com/settings/api-keys
2. 点击 "Create API Key"
3. 复制生成的密钥
```

**Step 3: 配置 .env 文件**
```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls_xxxxxxxxxxxxxxxxxxxxx
LANGCHAIN_PROJECT=Stock_Agent_2026
```

### 在项目中的位置：
```python
# config.py
LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "false")
LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "Stock_Agent_2026")

# 自动集成，无需修改代码
```

### 查看追踪数据：
```
1. 每次运行 main.py 后
2. 访问 https://smith.langchain.com
3. 进入你的项目，查看完整的调用链、token 使用量等
```

### 优势：
- 实时查看 LLM 调用过程
- 调试工具调用问题
- 监控 token 消耗
- 版本控制和 A/B 测试

---

## 3️⃣ Tavily Search API（可选）

**用途**：获取最新的金融新闻和信息

### 配置步骤：

**Step 1: 注册 Tavily 账号**
- 访问：https://tavily.com
- 点击 "Sign up"
- 填写邮箱和密码

**Step 2: 获取 API 密钥**
```
1. 登录 https://app.tavily.com
2. 进入 "API keys" 部分
3. 复制你的 API 密钥
```

**Step 3: 添加到 .env 文件**
```env
TAVILY_API_KEY=tvly_xxxxxxxxxxxxxxxxxxxxx
```

### 在项目中的使用位置：
```python
# main.py
def initialize_search_tool():
    if not config.TAVILY_API_KEY:
        print_warning("TAVILY_API_KEY 未设置")
        return None
    
    search_tool = TavilySearchResults(
        max_results=config.TAVILY_MAX_RESULTS,
        api_key=config.TAVILY_API_KEY  # ← 这里
    )
    return search_tool
```

### 定价：
- 免费计划：每月 20 个请求
- 付费计划：$10-$100+/月

### 验证：
```bash
python test.py  # 第三个测试检查搜索功能
```

---

## 4️⃣ yfinance（免费，无需密钥）

**用途**：获取实时股票数据

### 说明：
- yfinance 是完全**免费的**，无需 API 密钥
- 直接从 Yahoo Finance 获取数据
- 无配额限制（合理使用）

### 在项目中的使用位置：
```python
# main.py
@tool
def get_stock_price(ticker: str) -> str:
    stock = yf.Ticker(ticker)  # ← 无需密钥
    data = stock.history(period="1d")
    
@tool  
def calculate_financial_metrics(ticker: str) -> str:
    stock = yf.Ticker(ticker)  # ← 这里也无需密钥
    info = stock.info
```

### 支持的数据：
- 实时价格
- 历史数据
- 财务报表
- 公司信息
- 技术指标

---

## 5️⃣ ChromaDB（本地向量数据库，免费）

**用途**：存储和检索 PDF 文档的向量

### 说明：
- ChromaDB 是完全**本地免费**的
- 无需外部 API 密钥
- 数据存储在 `./chroma_db` 文件夹

### 在项目中的使用位置：
```python
# main.py
def setup_retriever(...):
    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory=config.CHROMA_DB_PATH,  # ./chroma_db
        collection_name=config.CHROMA_COLLECTION_NAME
    )

# config.py
CHROMA_DB_PATH = "./chroma_db"
CHROMA_COLLECTION_NAME = "financial_reports"
```

---

## 🔄 完整配置流程

### 最小配置（仅需一个 API）：
```env
# .env 文件
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx
```
运行：`python main.py`

### 完整配置（所有功能）：
```env
# 必需
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx

# 强烈推荐（调试和监控）
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls_xxxxxxxxxxxxxxxxxxxxx
LANGCHAIN_PROJECT=Stock_Agent_2026

# 可选（搜索功能）
TAVILY_API_KEY=tvly_xxxxxxxxxxxxxxxxxxxxx

# 本地配置（不需要修改）
# yfinance - 免费，无需配置
# ChromaDB - 本地免费，无需配置
```

---

## 📊 各个 API 的成本估算

| API | 最小配置 | 小型项目 | 商用项目 |
|-----|---------|---------|---------|
| OpenAI | 免费额度 | $10-20/月 | $100+/月 |
| LangSmith | 免费 | 免费 | $19+/月 |
| Tavily | 免费 (20请求/月) | $10/月 | $100+/月 |
| yfinance | 免费 | 免费 | 免费 |
| ChromaDB | 免费 | 免费 | 免费 |
| **总计** | **免费** | **$20-30/月** | **$200+/月** |

---

## 🧪 验证配置

### 运行诊断脚本：
```bash
python test.py
```

这将依次测试：
1. ✓ OpenAI API 连接
2. ✓ yfinance 股价查询
3. ✓ Tavily 搜索功能
4. ✓ OpenAI Embeddings
5. ✓ 环境配置检查

### 运行完整项目：
```bash
python main.py
```

如果看到以下输出，说明所有配置都正确：
```
🤖 金融股票分析智能体 v1.0
================================================

[1] 初始化 LLM 模型...
✓ 使用模型: gpt-3.5-turbo
✓ LLM 初始化成功

[2] 初始化 RAG 检索系统...
ℹ PDF 文件 'research_report.pdf' 不存在
可选：将研报 PDF 放在项目根目录...

[3] 初始化搜索工具...
✓ 搜索工具初始化成功

[4] 创建智能体...
✓ 已添加 RAG 工具: query_research_report
✓ 已添加搜索工具: tavily_search_results_json
✓ 已添加股价工具: get_stock_price
✓ 已添加财务指标工具: calculate_financial_metrics
✓ 已注册 4 个工具
✓ 智能体创建成功

[5] 发起测试查询...
```

---

## 🔐 安全建议

### API 密钥管理：
1. **不要** commit `.env` 文件到 Git
2. 定期轮换 API 密钥
3. 为每个应用创建独立的密钥
4. 设置 API 使用额度限制

### 示例（在 OpenAI 中）：
```
1. 访问 https://platform.openai.com/account/billing/limits
2. 设置 "Hard limit" 防止超支
3. 定期检查使用情况
```

---

## 💡 优化建议

### 降低成本：
- 使用 GPT-3.5-turbo 而不是 GPT-4（快 10 倍、便宜 10 倍）
- 实现 embeddings 缓存
- 减少 retrieve_k（返回结果数）

### 提高性能：
- 使用 GPT-4 进行复杂分析
- 增加 chunk_size 和 overlap
- 使用 Pinecone 代替本地 Chroma（用于大规模）

### 监控和调试：
- 每次运行后查看 LangSmith 仪表板
- 分析 token 使用量
- 优化 prompt 和 embeddings

---

## 📞 常见问题

**Q: 我没有信用卡，能用免费版吗？**
A: 可以。yfinance 和 ChromaDB 都是完全免费的。OpenAI 有 $5 免费额度（新账户）。

**Q: API 密钥泄露了怎么办？**
A: 立即删除该密钥，创建新的，更新 .env 文件。

**Q: 如何降低成本？**
A: 使用较便宜的模型（GPT-3.5），减少 API 调用，使用缓存。

**Q: 能离线使用吗？**
A: 可以，如果只用本地 PDF（不用搜索）。关闭搜索和网络功能。

---

## 🎯 快速开始清单

- [ ] 获取 OpenAI API 密钥：https://platform.openai.com/api-keys
- [ ] （可选）获取 LangSmith 密钥：https://smith.langchain.com/settings/api-keys
- [ ] （可选）获取 Tavily 密钥：https://tavily.com
- [ ] 编辑 `.env` 文件填入密钥
- [ ] 运行 `python test.py` 验证配置
- [ ] 运行 `python main.py` 启动项目

---

**祝您使用愉快！** 🚀
