# 🏗️ 项目架构与开发者指南

## 项目架构概览

```
┌─────────────────────────────────────────────────────────────┐
│                     用户交互层                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐   │
│  │  main.py     │    │ examples.py  │    │   test.py    │   │
│  │  (主程序)    │    │  (示例演示)  │    │  (功能测试)  │   │
│  └──────────────┘    └──────────────┘    └──────────────┘   │
└─────────────────────────────────────────────────────────────┘
            ↓                    ↓                    ↓
┌─────────────────────────────────────────────────────────────┐
│                     智能体核心层                             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  create_financial_agent()                            │   │
│  │  - 创建 LangGraph ReAct 智能体                        │   │
│  │  - 整合所有工具                                      │   │
│  │  - 处理智能推理和工具调用                            │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
    ↓                ↓                ↓                 ↓
┌────────────┐  ┌────────────┐  ┌──────────┐  ┌────────────┐
│  RAG 模块  │  │ 股价查询   │  │ 搜索模块 │  │ 配置管理   │
│            │  │            │  │          │  │            │
│ setup_    │  │ get_stock_ │  │ Tavily   │  │ config.py  │
│ retriever │  │ price()    │  │ Search   │  │            │
│            │  │            │  │          │  │ utils.py   │
└────────────┘  └────────────┘  └──────────┘  └────────────┘
    ↓                ↓                ↓
┌────────────┐  ┌────────────┐  ┌──────────┐
│   PDF      │  │  yfinance  │  │  OpenAI  │
│  Loader    │  │            │  │  API     │
│            │  │  Stock     │  │          │
│ PyPDF      │  │  Data      │  │ Tavily   │
└────────────┘  └────────────┘  └──────────┘
    ↓                                  ↓
┌────────────────────────────────────────────┐
│          外部服务与数据库                  │
│  ┌────────────────┐  ┌─────────────────┐  │
│  │ Chroma Vector  │  │  LangSmith      │  │
│  │ Database       │  │  Tracing        │  │
│  └────────────────┘  └─────────────────┘  │
└────────────────────────────────────────────┘
```

## 核心模块说明

### 1. main.py - 主程序

**职责**: 智能体的主入口和核心实现

**关键函数**:

| 函数 | 功能 | 输入 | 输出 |
|------|------|------|------|
| `initialize_model()` | 初始化 LLM | - | ChatOpenAI 对象 |
| `setup_retriever(file_path)` | 设置 RAG 检索器 | PDF 路径 | Retriever 对象 |
| `create_rag_tool(retriever)` | 将检索器包装成工具 | Retriever | LangChain Tool |
| `get_stock_price(ticker)` | 查询股价 | 股票代码 | 股价信息字符串 |
| `initialize_search_tool()` | 初始化搜索工具 | - | TavilySearchResults |
| `create_financial_agent()` | 创建智能体 | llm, retriever, search | Agent 对象 |
| `main()` | 主程序流程 | - | - |

**代码流程**:
```python
main() 
  → initialize_model()          # 初始化 LLM
  → setup_retriever()           # 初始化 RAG
  → initialize_search_tool()    # 初始化搜索
  → create_financial_agent()    # 创建智能体
  → app.invoke()                # 执行查询
```

### 2. config.py - 配置管理

**职责**: 集中管理所有配置参数

**配置分类**:

```python
class Config:
    # API 密钥
    OPENAI_API_KEY           # OpenAI API 密钥
    TAVILY_API_KEY           # Tavily 搜索密钥
    LANGCHAIN_API_KEY        # LangSmith 密钥
    
    # LangSmith 追踪
    LANGCHAIN_TRACING_V2     # 追踪启用/禁用
    LANGCHAIN_PROJECT        # 项目名称
    
    # 模型配置
    MODEL_NAME               # 使用的模型（gpt-3.5-turbo/gpt-4）
    MODEL_TEMPERATURE        # 温度参数（0-1）
    
    # RAG 配置
    CHUNK_SIZE               # 文本块大小
    CHUNK_OVERLAP            # 文本块重叠
    CHROMA_DB_PATH          # 向量库路径
    
    # 检索配置
    RETRIEVER_K              # 返回结果数
    
    # 智能体配置
    AGENT_MAX_ITERATIONS     # 最大迭代次数
    AGENT_VERBOSE            # 详细日志
```

**使用示例**:
```python
from config import config

# 访问配置
api_key = config.OPENAI_API_KEY
chunk_size = config.CHUNK_SIZE

# 验证配置
config.validate()  # 检查必需的API密钥
```

### 3. utils.py - 工具函数库

**功能分类**:

**输出格式化**:
- `print_header()` - 打印标题
- `print_step()` - 打印步骤
- `print_success()` - 成功消息
- `print_error()` - 错误消息
- `print_warning()` - 警告消息

**数据处理**:
- `save_conversation()` - 保存对话记录
- `format_response()` - 格式化回应
- `validate_pdf_exists()` - 验证 PDF 存在

**高级格式化**:
- `OutputFormatter.format_stock_info()` - 格式化股票信息
- `OutputFormatter.format_document_chunk()` - 格式化文档片段
- `OutputFormatter.format_search_result()` - 格式化搜索结果

### 4. test.py - 功能测试

**测试项目**:

1. **test_openai_connection()** - OpenAI API 连接
2. **test_stock_price()** - yfinance 功能
3. **test_search()** - Tavily 搜索功能
4. **test_embeddings()** - OpenAI Embeddings
5. **test_environment()** - 环境和配置检查

**运行方式**:
```bash
python test.py
```

### 5. examples.py - 示例演示

**三种模式**:

1. **演示模式** - 自动运行预设示例
2. **交互模式** - 用户输入自定义查询
3. **单查询模式** - 运行一个查询后退出

## 数据流说明

### 查询处理流程

```
用户输入查询
    ↓
[智能体接收消息]
    ↓
[LLM 分析需求]
    ↓
LLM 决定使用哪个工具
    ├─→ 股价查询工具？
    │   ├→ 调用 yfinance
    │   └→ 返回股价数据
    │
    ├─→ RAG 工具？
    │   ├→ 查询向量数据库
    │   └→ 返回相关文档片段
    │
    └─→ 搜索工具？
        ├→ 调用 Tavily API
        └→ 返回搜索结果
    ↓
[LLM 处理工具返回的结果]
    ↓
[LLM 生成最终回答]
    ↓
[返回给用户]
    ↓
[LangSmith 记录整个过程]（如启用）
```

## RAG 工作流

### 初始化阶段（首次运行）

```
PDF 文件
    ↓
PyPDFLoader.load()
    ↓
文本内容
    ↓
RecursiveCharacterTextSplitter.split_documents()
    ↓  (chunk_size=600, overlap=60)
文本片段列表
    ↓
OpenAIEmbeddings.embed_documents()
    ↓
向量空间中的片段
    ↓
Chroma.from_documents()
    ↓
向量数据库 (./chroma_db/)
```

### 查询阶段

```
用户查询 (如: "研报中提到什么？")
    ↓
OpenAIEmbeddings.embed_query()
    ↓
查询向量
    ↓
Chroma.similarity_search(query_vector)
    ↓  (top-k=3)
最相关的 3 个文本片段
    ↓
组织成上下文
    ↓
传给 LLM
    ↓
LLM 基于研报内容回答
```

## 配置优化建议

### 性能优化

**RAG 优化**:
```python
# 处理大型 PDF
CHUNK_SIZE = 800        # 更大的块获得更多上下文
CHUNK_OVERLAP = 100     # 更多重叠以保持连贯性
RETRIEVER_K = 5         # 返回更多结果进行聚合

# 向量化优化
# 使用更强大的 embedding 模型（如果可用）
```

**模型优化**:
```python
MODEL_NAME = "gpt-4"          # 更强大的推理
MODEL_TEMPERATURE = 0.3       # 降低＝更确定的回答
AGENT_MAX_ITERATIONS = 15     # 更多迭代以解决复杂问题
```

### 成本优化

```python
MODEL_NAME = "gpt-3.5-turbo"    # 更便宜的模型
CHUNK_SIZE = 400                # 较小的块＝较少的向量化
RETRIEVER_K = 1                 # 仅检索最相关的结果
TAVILY_MAX_RESULTS = 1          # 限制搜索结果
```

## 扩展指南

### 添加新工具

```python
@tool
def my_new_tool(input_param: str) -> str:
    """
    工具描述
    
    Args:
        input_param: 输入描述
    
    Returns:
        str: 输出描述
    """
    # 实现逻辑
    return "结果"

# 在 create_financial_agent() 中添加
tools.append(my_new_tool)
```

### 添加新的数据源

```python
# 例如：添加 Alpha Vantage 股票数据
from alpha_vantage.timeseries import TimeSeries

ts = TimeSeries(key='YOUR_API_KEY')

@tool
def get_technical_indicators(ticker: str) -> str:
    """获取技术指标"""
    data, meta = ts.get_daily(symbol=ticker)
    # 处理和格式化数据
    return formatted_data
```

### 自定义 LLM

```python
# 使用其他 LLM 提供商
from langchain.llms import LlamaCpp  # 本地模型
from langchain_community.chat_models import ChatAnthropic  # Claude

# 在 initialize_model() 中替换
llm = ChatAnthropic(
    model="claude-2",
    api_key=config.ANTHROPIC_API_KEY
)
```

## 错误处理

### 常见错误和解决方案

| 错误 | 原因 | 解决方案 |
|------|------|--------|
| OPENAI_API_KEY 未设置 | .env 配置缺失 | 编辑 .env，添加 API 密钥 |
| ModuleNotFoundError | 依赖未安装 | `pip install -r requirements.txt` |
| ChromaDB 错误 | 数据库损坏 | 删除 `chroma_db/` 文件夹 |
| 无法加载 PDF | 文件不存在或损坏 | 检查文件名和路径 |
| 搜索失败 | TAVILY_API_KEY 配置错误 | 验证 TAVILY_API_KEY |

## 开发工作流

### 本地开发

```bash
# 1. 设置环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或
venv\Scripts\activate  # Windows

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行测试
python test.py

# 4. 开发调试
python main.py  # 或运行特定功能的脚本

# 5. 查看追踪
# 访问 LangSmith 仪表板
```

### 调试技巧

```python
# 启用详细日志
from config import DevelopmentConfig
config = DevelopmentConfig()
config.AGENT_VERBOSE = True

# 添加调试输出
from utils import print_info
print_info(f"Debug: {variable}")

# 保存中间结果
from utils import save_conversation
save_conversation(query, final_response, "debug_log.json")
```

## 性能监控

### LangSmith 仪表板

- 访问 https://smith.langchain.com
- 查看每个 AI 调用的详细信息
- 分析 token 使用量
- 调查错误和延时

### 本地日志

```python
# 对话记录自动保存
# 查看 conversation_log.json

import json

with open("conversation_log.json", "r") as f:
    logs = json.load(f)
    
for log in logs:
    print(f"时间: {log['timestamp']}")
    print(f"查询: {log['query']}")
    print(f"回应: {log['response']}")
```

## 最佳实践

1. **配置管理**
   - 使用 `config.py` 管理所有配置
   - 不同环境用不同的配置类

2. **错误处理**
   - 在 `main()` 中使用 try-except 捕获错误
   - 使用 `print_error()` 报告错误

3. **代码镜像**
   - 函数保持简洁和专一职责
   - 使用类型提示提高代码质量
   - 添加文档字符串

4. **日志记录**
   - 使用 utils 中的打印函数
   - 保存重要的对话记录
   - 启用 LangSmith 追踪

5. **模块化设计**
   - 工具放在单独的模块中
   - 配置集中管理
   - 定期重构以保持代码清洁

---

**更多帮助请参考 README.md 和 QUICKSTART.md**
