# 🚀 快速开始指南

## 项目已初始化成功！

您的金融股票分析智能体项目已完全设置。以下是快速开始步骤：

## 📋 项目文件结构

```
langchain/
├── main.py                    # 主程序（核心智能体实现）
├── config.py                  # 项目配置管理
├── utils.py                   # 工具函数库
├── test.py                    # 功能测试脚本
├── examples.py                # 示例查询脚本
├── .env                       # 环境变量配置（需填入 API 密钥）
├── requirements.txt           # Python 依赖列表
├── setup.bat                  # Windows 初始化脚本
├── setup.sh                   # Linux/macOS 初始化脚本
├── .gitignore                 # Git 忽略文件列表
├── README.md                  # 详细项目文档
└── QUICKSTART.md             # 本文件（快速开始指南）
```

## ⚡ 5 分钟快速开始

### 步骤 1: 安装依赖

**Windows:**
```bash
setup.bat
```

**Linux/macOS:**
```bash
chmod +x setup.sh
./setup.sh
```

或手动安装：
```bash
pip install -r requirements.txt
```

### 步骤 2: 配置 API 密钥

编辑 `.env` 文件，填入您的 API 密钥：

```env
# 必需（OpenAI）
OPENAI_API_KEY=sk-your-key-here

# 可选（Tavily 搜索）
TAVILY_API_KEY=tvly-your-key-here

# 可选（LangSmith 追踪）
LANGCHAIN_API_KEY=ls_your-key-here
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=Stock_Agent_2026
```

### 步骤 3: 运行智能体

```bash
python main.py
```

系统将自动运行一个测试查询，分析英伟达（NVDA）的投资价值。

## 🧪 验证安装

运行功能测试确保所有组件正常：

```bash
python test.py
```

## 🎯 使用示例

### 演示模式（推荐新用户）

```bash
python examples.py
```

选择 **选项 1 (演示模式)**，查看自动化示例。

### 交互模式（自定义查询）

```bash
python examples.py
```

选择 **选项 2 (交互模式)**，输入您的问题。

### 示例查询

```
1. "英伟达（NVDA）的当前股价是多少？"
2. "最近的 GPU 芯片行业新闻有哪些？"
3. "NVDA 和 AMD 这两支股票哪个更值得投资？"
4. "根据研报，这家公司的主要产品是什么？"
```

## 📄 添加 PDF 研报（可选）

为了充分利用 RAG 功能：

1. 获取 PDF 文件（例如：行业分析报告、公司财报）
2. 放在项目根目录
3. 重命名为 `research_report.pdf`
4. 重新运行 `main.py`

系统会自动：
- 加载 PDF 并提取文本
- 将文本分割成 600 字符的片段（重叠 60 字符）
- 创建 OpenAI 向量嵌入
- 存储到本地 Chroma 向量数据库
- 集成到智能体的工具中

## 🔧 配置调整

### 改进 RAG 效果

编辑 `config.py`：

```python
# 增大块大小以获得更多上下文
CHUNK_SIZE = 800  # 从 600 改为 800

# 增加重叠以提高连贯性
CHUNK_OVERLAP = 100  # 从 60 改为 100

# 获取更多检索结果
RETRIEVER_K = 5  # 从 3 改为 5
```

### 更改 LLM 模型

编辑 `config.py`：

```python
# 改为更强大的模型
MODEL_NAME = "gpt-4"  # 从 gpt-3.5-turbo 改为 gpt-4

# 调整温度（降低＝更确定，提高＝更创意）
MODEL_TEMPERATURE = 0.3  # 保守分析
```

### 禁用 LangSmith 追踪

编辑 `.env`：

```env
LANGCHAIN_TRACING_V2=false
```

## 📊 查看 LangSmith 追踪

1. 确保 `LANGCHAIN_TRACING_V2=true` 和 `LANGCHAIN_API_KEY` 已设置
2. 访问 [LangSmith 仪表板](https://smith.langchain.com)
3. 登录并查看您的项目
4. 查看所有 AI 调用的详细信息和追踪

## 🛠️ 常见问题

**Q: "OPENAI_API_KEY 未设置"**  
A: 编辑 `.env` 文件，添加您的 OpenAI API 密钥

**Q: 导入错误 "No module named 'langchain'"**  
A: 运行 `pip install -r requirements.txt` 安装依赖

**Q: PDF 文件找不到**  
A: 确保 PDF 名为 `research_report.pdf` 并在项目根目录

**Q: 搜索功能不工作**  
A: 设置 `TAVILY_API_KEY` 或这部分功能将被跳过

**Q: 如何重置向量数据库**  
A: 删除 `chroma_db` 文件夹，重新运行 `main.py`

## 📚 项目功能说明

### 核心组件

| 组件 | 功能 | 文件 |
|------|------|------|
| **LLM** | 语言模型（GPT-3.5/GPT-4） | main.py |
| **RAG** | PDF 文档검索 | setup_retriever() |
| **股价工具** | yfinance 实时数据 | get_stock_price() |
| **搜索工具** | Tavily 网络搜索 | initialize_search_tool() |
| **智能体** | LangGraph ReAct 代理 | create_financial_agent() |
| **LangSmith** | AI 调用追踪 | 自动集成 |

### 工作流程

```
用户查询
    ↓
[智能体思考]
    ↓
[选择工具]
     ├→ [查询研报] → Chroma向量数据库
     ├→ [查询股价] → yfinance
     └→ [搜索新闻] → Tavily
    ↓
[整合结果]
    ↓
[生成回答]
    ↓
[LangSmith追踪]（如启用）
    ↓
用户看到答案
```

## 🚀 下一步

1. ✅ 配置 API 密钥
2. ✅ 运行 `python test.py` 验证
3. ✅ 运行 `python main.py` 体验基础功能
4. ✅ 运行 `python examples.py` 查看高级使用
5. ✅ 添加 PDF 研报以启用 RAG
6. ✅ 在 LangSmith 仪表板中查看追踪

## 📖 深入学习

- [LangChain 官方文档](https://python.langchain.com)
- [LangGraph 文档](https://langchain-doc.readthedocs.io/)
- [OpenAI APIReferenceocumentation](https://platform.openai.com/docs)
- [Tavily 搜索文档](https://tavily.com)
- [LangSmith 指南](https://smith.langchain.com)

## 💡 扩展建议

### 添加数据库查询
```python
# 连接 SQL 数据库
from langchain.sql_database import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///stock_data.db")
db_tool = create_sql_agent(llm, db, verbose=True)
```

### 自定义工具
```python
@tool
def my_custom_tool(input: str) -> str:
    """工具描述"""
    return "结果"
```

### 保存对话历史
```python
from utils import save_conversation

save_conversation(query, response)
```

## 📞 获取帮助

1. 检查 `README.md` 详细文档
2. 运行 `python test.py` 诊断问题
3. 查看 `config.py` 理解配置
4. 查看 `examples.py` 了解使用方法

## ✨ 项目特点

- 🤖 **智能体架构**: ReAct 模式，自动推理和使用工具
- 📄 **RAG 支持**: 本地 PDF 文档检索
- 📊 **实时数据**: 股票价格、市场指标
- 🔍 **网络搜索**: 最新的金融新闻和信息
- 📡 **完整追踪**: LangSmith 集成，追踪所有 AI 调用
- 🎯 **模块化设计**: 易于定制和扩展
- ⚙️ **灵活配置**: 集中式配置管理

---

**祝您使用愉快！有任何问题，请参考项目文档。** 🎉
