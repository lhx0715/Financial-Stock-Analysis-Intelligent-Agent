"""
金融股票分析智能体 - 基于 LangChain 和 LangGraph
使用 RAG、实时股价查询和新闻搜索整合的智能分析系统
"""

import os
from typing import Any, Optional
from pathlib import Path

# 导入配置和工具
from config import config
from utils import (
    print_header, print_step, print_success, print_error, 
    print_warning, print_info, print_separator, save_conversation,
    format_response, validate_pdf_exists, OutputFormatter
)

# ======================== 导入 LangChain 依赖 ========================
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.tools.retriever import create_retriever_tool
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage

import yfinance as yf


# ======================== 初始化 LLM 模型 ========================
def initialize_model():
    """
    初始化 ChatOpenAI 模型对象
    支持使用 OpenAI API 或兼容的服务（如 DeepSeek）
    """
    if not config.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY 未在 .env 文件中设置")
    
    llm = ChatOpenAI(
        model=config.MODEL_NAME,
        api_key=config.OPENAI_API_KEY,
        temperature=config.MODEL_TEMPERATURE
    )
    return llm


# ======================== RAG 检索增强生成逻辑 ========================
def setup_retriever(file_path: Optional[str] = None, folder_path: Optional[str] = None) -> Optional[Any]:
    """
    设置检索器：加载 PDF、分割文本、创建向量库和检索器
    支持单个 PDF 或整个文件夹的批量加载
    
    Args:
        file_path: 单个 PDF 文件路径（可选）
        folder_path: PDF 文件夹路径（可选）
        
    Returns:
        retriever: LangChain 检索器对象或 None
    """
    
    # 使用配置的路径（如果未提供参数）
    if file_path is None and folder_path is None:
        if config.ENABLE_BATCH_PDF_LOADING and os.path.exists(config.PDF_FOLDER):
            folder_path = config.PDF_FOLDER
        else:
            file_path = config.PDF_PATH
    
    all_documents = []
    
    # 场景 1: 加载文件夹中的所有 PDF
    if folder_path is not None:
        pdf_folder = Path(folder_path)
        
        if not pdf_folder.exists():
            print_warning(f"PDF 文件夹 {folder_path} 不存在")
            return None
        
        pdf_files = list(pdf_folder.glob("*.pdf"))
        
        if not pdf_files:
            print_warning(f"文件夹 {folder_path} 中没有 PDF 文件")
            return None
        
        print_success(f"在 {folder_path} 中找到 {len(pdf_files)} 个 PDF 文件")
        
        for pdf_file in pdf_files:
            try:
                print_info(f"加载 PDF: {pdf_file.name}")
                loader = PyPDFLoader(str(pdf_file))
                documents = loader.load()
                all_documents.extend(documents)
                print_success(f"  ✓ 已加载 {len(documents)} 页")
            except Exception as e:
                print_error(f"  ✗ 加载失败: {e}")
                continue
    
    # 场景 2: 加载单个 PDF
    else:
        if not validate_pdf_exists(file_path):
            print_warning(f"PDF 文件 {file_path} 不存在")
            return None
        
        print_info(f"加载 PDF 文件: {file_path}")
        loader = PyPDFLoader(file_path)
        all_documents = loader.load()
    
    if not all_documents:
        print_error("未能加载任何 PDF 文档")
        return None
    
    print_success(f"总共加载 {len(all_documents)} 页文档")
    
    # 2. 使用 RecursiveCharacterTextSplitter 进行文本切分
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        separators=["\n\n", "\n", " ", ""]
    )
    docs = text_splitter.split_documents(all_documents)
    print_success(f"文本已切分为 {len(docs)} 个片段")
    
    # 3. 创建 Embeddings 和 Chroma 向量数据库
    embeddings = OpenAIEmbeddings(
        api_key=config.OPENAI_API_KEY
    )
    
    # 使用本地 Chroma 数据库
    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory=config.CHROMA_DB_PATH,
        collection_name=config.CHROMA_COLLECTION_NAME
    )
    print_success(f"向量库已保存到: {config.CHROMA_DB_PATH}")
    
    # 4. 创建检索器
    retriever = vectorstore.as_retriever(
        search_type=config.RETRIEVER_SEARCH_TYPE,
        search_kwargs={"k": config.RETRIEVER_K}
    )
    
    return retriever


def create_rag_tool(retriever) -> Optional[Any]:
    """
    将检索器包装成 LangChain 工具
    
    Args:
        retriever: 检索器对象
        
    Returns:
        tool: LangChain 工具对象或 None
        tool: LangChain 工具对象
    """
    if retriever is None:
        return None
    
    query_research_report = create_retriever_tool(
        retriever,
        name="query_research_report",
        description="查询上传的金融研报内容。使用此工具获取关于特定公司或股票的分析信息。"
    )
    
    return query_research_report


# ======================== 实时股价查询工具 ========================
@tool
def get_stock_price(ticker: str) -> str:
    """
    使用 yfinance 获取实时股价信息
    
    Args:
        ticker: 股票代码（如 'NVDA', 'AAPL'）
        
    Returns:
        str: 股价和相关信息
    """
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(period="1d")
        info = stock.info
        
        if data.empty:
            return f"无法获取 {ticker} 的股价数据"
        
        current_price = data['Close'].iloc[-1]
        previous_close = info.get('previousClose', 'N/A')
        market_cap = info.get('marketCap', 'N/A')
        pe_ratio = info.get('trailingPE', 'N/A')
        
        result = f"""
股票代码: {ticker}
当前价格: ${current_price:.2f}
前收价: ${previous_close}
市值: {market_cap}
市盈率 (P/E): {pe_ratio}
"""
        return result
    except Exception as e:
        return f"获取 {ticker} 的股价信息失败: {str(e)}"


# ======================== 财务指标计算工具 ========================
@tool
def calculate_financial_metrics(ticker: str) -> str:
    """
    计算并返回股票的关键财务指标
    包括: PE、PB、ROE、负债比、增长率等
    
    Args:
        ticker: 股票代码（如 'NVDA', 'AAPL'）
        
    Returns:
        str: 财务指标信息
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        quarterly_financials = stock.quarterly_financials
        
        # 提取各项指标
        pe_ratio = info.get('trailingPE', 'N/A')
        pb_ratio = info.get('priceToBook', 'N/A')
        roe = info.get('returnOnEquity', 'N/A')
        roa = info.get('returnOnAssets', 'N/A')
        debt_to_equity = info.get('debtToEquity', 'N/A')
        current_ratio = info.get('currentRatio', 'N/A')
        quick_ratio = info.get('quickRatio', 'N/A')
        
        # 盈利能力指标
        gross_margin = info.get('grossMargins', 'N/A')
        operating_margin = info.get('operatingMargins', 'N/A')
        profit_margin = info.get('profitMargins', 'N/A')
        
        # 增长指标
        revenue_growth = info.get('revenueGrowth', 'N/A')
        earnings_growth = info.get('earningsGrowth', 'N/A')
        
        # 股息相关
        dividend_yield = info.get('dividendYield', 'N/A')
        dividend_rate = info.get('dividendRate', 'N/A')
        
        # 格式化输出
        metrics_text = f"""
【财务指标分析 - {ticker}】

━━━ 估值指标 ━━━
市盈率 (P/E Ratio): {pe_ratio}
市净率 (P/B Ratio): {pb_ratio}
股债比: {debt_to_equity}

━━━ 盈利能力 ━━━
净资产收益率 (ROE): {roe}
总资产收益率 (ROA): {roa}
毛利率: {gross_margin}
营业利润率: {operating_margin}
净利润率: {profit_margin}

━━━ 偿债能力 ━━━
流动比率 (Current Ratio): {current_ratio}
速动比率 (Quick Ratio): {quick_ratio}
债权比 (Debt-to-Equity): {debt_to_equity}

━━━ 增长指标 ━━━
收入增长率: {revenue_growth}
收益增长率: {earnings_growth}

━━━ 股息信息 ━━━
股息收益率 (Dividend Yield): {dividend_yield}
股息率 (Dividend Rate): {dividend_rate}

【指标解读】
- P/E < 15: 估值偏低 | P/E 15-25: 合理估值 | P/E > 25: 估值较高
- P/B < 3: 估值合理 | P/B > 5: 估值较高
- ROE > 15%: 盈利能力强 | ROE > 20%: 非常优秀
- 流动比率 1.5-3: 合理范围 | 流动比率 < 1: 短期偿债压力
"""
        return metrics_text
    except Exception as e:
        return f"计算 {ticker} 的财务指标失败: {str(e)}"


# ======================== 搜索工具 ========================
def initialize_search_tool() -> Optional[TavilySearchResults]:
    """
    初始化 Tavily 搜索工具用于获取最新的金融新闻
    
    Returns:
        search_tool: TavilySearchResults 工具对象或 None
    """
    if not config.TAVILY_API_KEY:
        print_warning("TAVILY_API_KEY 未设置，搜索功能将不可用")
        return None
    
    search_tool = TavilySearchResults(
        max_results=config.TAVILY_MAX_RESULTS,
        api_key=config.TAVILY_API_KEY
    )
    return search_tool


# ======================== 构建智能体 ========================
def create_financial_agent(llm, retriever, search_tool):
    """
    使用 LangGraph 创建智能体，整合所有工具
    
    Args:
        llm: 语言模型对象
        retriever: 检索器对象
        search_tool: 搜索工具
        
    Returns:
        app: 智能体应用
    """
    # 收集所有工具
    tools = [get_stock_price, calculate_financial_metrics]
    
    # 添加 RAG 工具
    if retriever is not None:
        rag_tool = create_rag_tool(retriever)
        if rag_tool is not None:
            tools.append(rag_tool)
            print_info("✓ 已添加 RAG 工具: query_research_report")
    
    # 添加搜索工具
    if search_tool is not None:
        tools.append(search_tool)
        print_info("✓ 已添加搜索工具: tavily_search_results_json")
    
    # 添加股价查询工具
    print_info("✓ 已添加股价工具: get_stock_price")
    print_info("✓ 已添加财务指标工具: calculate_financial_metrics")
    
    print_success(f"已注册 {len(tools)} 个工具")
    
    # 使用 LangGraph 创建 ReAct 智能体
    app = create_react_agent(
        llm, 
        tools,
        verbose=config.AGENT_VERBOSE
    )
    
    return app


# ======================== 主程序入口 ========================
def main():
    """
    主程序入口：初始化系统并发起测试查询
    """
    print_header("🤖 金融股票分析智能体 v1.0")
    
    # 验证配置
    try:
        config.validate()
    except ValueError as e:
        print_error(str(e))
        return
    
    # 1. 初始化模型
    print_step(1, "初始化 LLM 模型")
    try:
        llm = initialize_model()
        print_success(f"使用模型: {config.MODEL_NAME}")
        print_success("LLM 初始化成功")
    except Exception as e:
        print_error(f"LLM 初始化失败: {e}")
        return
    
    # 2. 初始化 RAG 系统（可选 - 如果有 PDF 文件）
    print_step(2, "初始化 RAG 检索系统")
    retriever = None
    
    if validate_pdf_exists(config.PDF_PATH):
        try:
            retriever = setup_retriever(config.PDF_PATH)
            print_success("RAG 系统初始化成功")
        except Exception as e:
            print_error(f"RAG 系统初始化失败: {e}")
    else:
        print_info(f"PDF 文件 '{config.PDF_PATH}' 不存在")
        print_info("可选：将研报 PDF 放在项目根目录，命名为 'research_report.pdf'")
    
    # 3. 初始化搜索工具
    print_step(3, "初始化搜索工具")
    search_tool = initialize_search_tool()
    if search_tool:
        print_success("搜索工具初始化成功")
    else:
        print_info("搜索工具初始化失败或 API 密钥未设置")
    
    # 4. 创建智能体
    print_step(4, "创建智能体")
    try:
        app = create_financial_agent(llm, retriever, search_tool)
        print_success("智能体创建成功")
    except Exception as e:
        print_error(f"智能体创建失败: {e}")
        return
    
    # 5. 发起测试查询
    print_step(5, "发起测试查询")
    print_separator()
    
    query = "根据我上传的研报和目前的实时股价，分析英伟达（NVDA）现在的投资价值"
    print(f"📝 查询: {query}\n")
    
    try:
        # 调用智能体
        response = app.invoke({
            "messages": [
                HumanMessage(content=query)
            ]
        })
        
        # 输出结果
        print_separator("─")
        print("🤖 智能体回应:\n")
        
        if "messages" in response:
            last_message = response["messages"][-1]
            content = format_response(last_message.content, max_lines=100)
            print(content)
            
            # 保存对话记录
            save_conversation(query, content)
            print_success("对话已保存到 conversation_log.json")
        else:
            print(response)
        
    except Exception as e:
        print_error(f"查询执行失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 50)
    if config.LANGCHAIN_TRACING_V2:
        print_success("✓ LangSmith 追踪已启用")
        print_info(f"  项目: {config.LANGCHAIN_PROJECT}")
        print_info("  所有调用都会被自动记录")
    else:
        print_info("LangSmith 追踪未启用")
    print("=" * 50)


if __name__ == "__main__":
    main()
