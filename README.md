# 金融股票分析智能体

基于 LangChain 和 LangGraph 的 AI 驱动的金融股票分析系统，支持 RAG、实时股价查询和新闻搜索。

## 项目特性

- 🤖 **智能体架构**: 使用 LangGraph 的 ReAct Agent
- 📄 **RAG 检索系统**: 通过 ChromaDB 和 OpenAI Embeddings 进行本地文档检索
- 📊 **实时股价**: 使用 yfinance 获取实时股票数据
- 🔍 **新闻搜索**: 集成 Tavily 搜索工具获取最新金融新闻
- 📡 **LangSmith 追踪**: 自动记录和追踪所有 AI 调用过程

## 项目结构

```
.
├── main.py              # 主程序，包含完整的智能体实现
├── .env                 # 环境变量配置（需要填入 API 密钥）
├── requirements.txt     # Python 依赖列表
├── research_report.pdf  # 可选：用户上传的 PDF 研报
└── chroma_db/          # 向量数据库存储目录（自动创建）
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

编辑 `.env` 文件，填入您的 API 密钥：

```
OPENAI_API_KEY=sk-...                    # OpenAI API 密钥（必需）
TAVILY_API_KEY=tvly-...                 # Tavily 搜索 API 密钥（可选）
LANGCHAIN_TRACING_V2=true               # 启用 LangSmith 追踪
LANGCHAIN_API_KEY=ls_...                # LangSmith API 密钥（可选）
LANGCHAIN_PROJECT=Stock_Agent_2026      # 项目名称
```

### 3. 准备 PDF 研报（可选）

- 将 PDF 文件放在项目根目录，命名为 `research_report.pdf`
- 程序会自动加载并建立向量索引

### 4. 运行程序

```bash
python main.py
```

## 核心功能説明

### RAG 检索系统

- **加载**: 使用 `PyPDFLoader` 加载本地 PDF
- **切分**: `RecursiveCharacterTextSplitter` (chunk_size=600, overlap=60)
- **向量化**: `OpenAIEmbeddings` 生成向量
- **存储**: `Chroma` 本地向量数据库
- **检索**: 相似度搜索，返回 top-3 结果

### 工具集

| 工具名 | 功能 | 来源 |
|------|------|------|
| `get_stock_price` | 获取实时股价和基本信息 | yfinance |
| `query_research_report` | 查询上传的 PDF 研报 | ChromaDB |
| `TavilySearchResults` | 搜索最新金融新闻 | Tavily API |

### 智能体架构

使用 `LangGraph` 的 `create_react_agent` 构建，特点：

- ReAct (Reasoning + Acting) 范式
- 自动调用合适的工具
- 支持多轮对话和推理
- 自动集成 LangSmith 追踪

## 使用示例

### 基础查询

```python
python main.py
```

系统会自动执行预设的测试查询：
> "根据我上传的研报和目前的实时股价，分析英伟达（NVDA）现在的投资价值"

### 自定义查询

修改 `main.py` 中 `main()` 函数的 `query` 变量：

```python
query = "你想问的问题"
```

例子：
- "AAPL 的股价趋势如何？"
- "最近 AI 芯片行业的新闻是什么？"
- "根据研报，这家公司的主要产品是什么？"

## 配置说明

### 文本切分参数

- `chunk_size=600`: 每个文本块的字符数
- `chunk_overlap=60`: 相邻块之间的重叠字符数

调整建议：
- 增加 chunk_size 获得更长的上下文
- 增加 overlap 提高检索的连贯性

### 检索参数

- `search_type="similarity"`: 使用相似度搜索
- `k=3`: 返回最相关的 3 个片段

### 模型配置

默认使用 `gpt-3.5-turbo`，可修改为：
- `gpt-4`: 更强大的模型
- 其他兼容 OpenAI API 的模型

## LangSmith 集成

所有 AI 调用都会自动追踪和记录到 LangSmith：

1. 设置 `LANGCHAIN_TRACING_V2=true` 启用追踪
2. 提供有效的 `LANGCHAIN_API_KEY`
3. 在 [LangSmith 仪表板](https://smith.langchain.com) 查看详细信息

## 常见问题

### 1. ImportError: No module named 'langchain'

```bash
pip install -r requirements.txt
```

### 2. "OPENAI_API_KEY 未设置"

编辑 `.env` 文件，确保填入有效的 OpenAI API 密钥。

### 3. Chroma 错误

删除 `chroma_db` 目录重新运行：

```bash
rm -rf chroma_db
python main.py
```

### 4. PDF 文件找不到

确保 PDF 文件在项目根目录，名称为 `research_report.pdf`。

## 扩展建议

### 添加更多数据源

```python
# 添加网络爬虫
from langchain.document_loaders import WebBaseLoader

# 添加数据库查询
from langchain.tools import Tool
```

### 自定义工具

```python
@tool
def custom_tool(input: str) -> str:
    """自定义工具描述"""
    return "result"
```

### 调整智能体行为

```python
# 修改 temperature 控制创意度
llm = ChatOpenAI(..., temperature=0.3)

# 修改 max_iterations 控制循环次数
response = app.invoke(..., config={"recursion_limit": 10})
```

## 技术栈

- **LangChain**: AI 应用框架
- **LangGraph**: 智能体编排
- **OpenAI**: 语言模型和向量化
- **ChromaDB**: 向量数据库
- **yfinance**: 股票数据
- **Tavily**: 网络搜索
- **Python 3.8+**

## 许可证

MIT

## 支持

遇到问题？检查 LangSmith 仪表板的调用日志获取更多诊断信息。
