"""
示例查询脚本
演示如何向智能体发起各种不同的查询
"""

import os
from dotenv import load_dotenv

load_dotenv()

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

from config import config
from utils import print_header, print_step, print_separator
import yfinance as yf

# ======================== 导入主程序中的函数 ========================
from main import (
    initialize_model,
    setup_retriever,
    create_rag_tool,
    initialize_search_tool,
    get_stock_price,
    create_financial_agent
)


# ======================== 查询示例 ========================
QUERY_EXAMPLES = [
    {
        "name": "基础股价查询",
        "query": "英伟达（NVDA）的当前股价是多少？"
    },
    {
        "name": "综合分析",
        "query": "根据我上传的研报和目前的实时股价，分析英伟达（NVDA）现在的投资价值"
    },
    {
        "name": "行业新闻",
        "query": "最近的 GPU 芯片行业新闻有哪些？"
    },
    {
        "name": "技术分析",
        "query": "NVDA 和 AMD 这两支股票相比，哪个更值得投资？"
    },
    {
        "name": "研报查询",
        "query": "根据研报，这家公司的主要产品线是什么？"
    },
]


def run_query(app, query: str):
    """运行单个查询"""
    print_separator("─")
    print(f"📝 查询: {query}\n")
    
    try:
        response = app.invoke({
            "messages": [
                HumanMessage(content=query)
            ]
        })
        
        print("🤖 回应:\n")
        if "messages" in response:
            last_message = response["messages"][-1]
            print(last_message.content)
        else:
            print(response)
        
        return True
    except Exception as e:
        print(f"❌ 查询失败: {e}")
        return False


def interactive_mode(app):
    """交互模式 - 允许用户输入自定义查询"""
    print_separator()
    print("📌 进入交互模式（输入 'quit' 或 'exit' 退出）\n")
    
    while True:
        user_query = input("👤 输入您的查询: ").strip()
        
        if user_query.lower() in ['quit', 'exit', 'q']:
            print("👋 退出交互模式")
            break
        
        if not user_query:
            continue
        
        run_query(app, user_query)
        print()


def demo_mode(app):
    """演示模式 - 运行预设的示例查询"""
    print_header("🎯 示例查询演示")
    
    print("以下是一些示例查询，展示智能体的各种能力：\n")
    
    for i, example in enumerate(QUERY_EXAMPLES, 1):
        print(f"\n{'='*50}")
        print(f"示例 {i}: {example['name']}")
        print(f"{'='*50}\n")
        
        run_query(app, example['query'])
        
        # 询问是否继续
        if i < len(QUERY_EXAMPLES):
            print()
            cont = input("继续下一个示例? (y/n, 默认: y): ").strip().lower()
            if cont in ['n', 'no']:
                break
    
    print("\n" + "="*50)
    print("演示完成！")


def main():
    """主函数"""
    print_header("📊 金融股票分析智能体 - 查询演示", width=50)
    
    # 初始化系统
    print("\n初始化系统...")
    
    try:
        llm = initialize_model()
        print("✓ LLM 初始化成功")
    except Exception as e:
        print(f"✗ 初始化失败: {e}")
        return
    
    retriever = None
    if os.path.exists(config.PDF_PATH):
        try:
            retriever = setup_retriever(config.PDF_PATH)
            print("✓ RAG 系统初始化成功")
        except Exception as e:
            print(f"⚠ RAG 初始化失败: {e}")
    else:
        print(f"ℹ PDF 文件不存在，RAG 功能不可用")
    
    search_tool = initialize_search_tool()
    if search_tool:
        print("✓ 搜索工具初始化成功")
    
    try:
        app = create_financial_agent(llm, retriever, search_tool)
        print("✓ 智能体创建成功\n")
    except Exception as e:
        print(f"✗ 智能体创建失败: {e}")
        return
    
    # 选择模式
    print("\n选择运行模式:")
    print("  1. 演示模式 (推荐) - 查看预设的示例查询")
    print("  2. 交互模式 - 输入自定义查询")
    print("  3. 单个查询 - 运行一个查询后退出")
    print("  4. 退出")
    
    choice = input("\n请输入选择 (1-4): ").strip()
    
    if choice == "1":
        demo_mode(app)
    elif choice == "2":
        interactive_mode(app)
    elif choice == "3":
        query = input("请输入查询: ").strip()
        if query:
            run_query(app, query)
    elif choice in ["4", "exit", "quit"]:
        print("👋 再见！")
    else:
        print("无效选择，默认进入演示模式\n")
        demo_mode(app)


if __name__ == "__main__":
    main()
