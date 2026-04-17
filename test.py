"""
功能测试脚本
测试智能体的各个独立组件
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults
import yfinance as yf

from config import config
from utils import print_header, print_step, print_success, print_error, print_separator

# ======================== 测试 1: API 连接 ========================
def test_openai_connection():
    """测试 OpenAI API 连接"""
    print_step(1, "测试 OpenAI API 连接")
    
    try:
        llm = ChatOpenAI(
            model=config.MODEL_NAME,
            api_key=config.OPENAI_API_KEY,
            temperature=0.7
        )
        
        # 测试简单查询
        response = llm.invoke("简单测试: 1+1等于几?")
        print_success(f"OpenAI 连接成功")
        print(f"  回应: {response.content[:50]}...")
        return True
    except Exception as e:
        print_error(f"OpenAI 连接失败: {e}")
        return False


# ======================== 测试 2: 股价查询 ========================
def test_stock_price():
    """测试股价查询功能"""
    print_step(2, "测试股价查询功能")
    
    try:
        ticker = "NVDA"
        stock = yf.Ticker(ticker)
        data = stock.history(period="1d")
        
        if not data.empty:
            price = data['Close'].iloc[-1]
            print_success(f"{ticker} 股价查询成功")
            print(f"  当前价格: ${price:.2f}")
            return True
        else:
            print_error(f"无法获取 {ticker} 的数据")
            return False
    except Exception as e:
        print_error(f"股价查询失败: {e}")
        return False


# ======================== 测试 3: 搜索功能 ========================
def test_search():
    """测试 Tavily 搜索功能"""
    print_step(3, "测试搜索功能")
    
    if not config.TAVILY_API_KEY:
        print_error("TAVILY_API_KEY 未设置")
        return False
    
    try:
        search = TavilySearchResults(
            max_results=1,
            api_key=config.TAVILY_API_KEY
        )
        
        results = search.invoke({"query": "NVIDIA stock price"})
        print_success("搜索功能正常")
        print(f"  找到 {len(results)} 个结果")
        if results:
            print(f"  第一个结果: {results[0][:100]}...")
        return True
    except Exception as e:
        print_error(f"搜索功能测试失败: {e}")
        return False


# ======================== 测试 4: Embeddings ========================
def test_embeddings():
    """测试 OpenAI Embeddings"""
    print_step(4, "测试 OpenAI Embeddings")
    
    try:
        embeddings = OpenAIEmbeddings(api_key=config.OPENAI_API_KEY)
        
        # 测试单个文本的向量化
        text = "英伟达是一家专注于 GPU 和人工智能芯片的公司"
        embedding = embeddings.embed_query(text)
        
        print_success("Embeddings 功能正常")
        print(f"  向量维度: {len(embedding)}")
        return True
    except Exception as e:
        print_error(f"Embeddings 测试失败: {e}")
        return False


# ======================== 测试 5: 环境检查 ========================
def test_environment():
    """检查项目环境和配置"""
    print_step(5, "环境检查")
    
    checks = {
        "OPENAI_API_KEY": "✓" if config.OPENAI_API_KEY else "✗",
        "TAVILY_API_KEY": "✓" if config.TAVILY_API_KEY else "⚠",
        "LANGCHAIN_API_KEY": "✓" if config.LANGCHAIN_API_KEY else "⚠",
        "LangSmith 追踪": "启用" if config.LANGCHAIN_TRACING_V2 else "禁用",
        "PDF 文件": "存在" if os.path.exists(config.PDF_PATH) else "不存在",
        "Chroma DB": config.CHROMA_DB_PATH,
    }
    
    for key, value in checks.items():
        status = "✓" if "✓" in str(value) else "⚠" if "⚠" in str(value) else ""
        print(f"  {status} {key}: {value}")
    
    return True


# ======================== 主函数 ========================
def run_all_tests():
    """运行所有测试"""
    print_header("🧪 功能测试套件", width=50)
    
    tests = [
        ("OpenAI API", test_openai_connection),
        ("股价查询", test_stock_price),
        ("搜索功能", test_search),
        ("Embeddings", test_embeddings),
        ("环境检查", test_environment),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print()
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            print_error(f"{test_name} 测试异常: {e}")
            results[test_name] = False
    
    # 总结
    print()
    print_separator("=")
    print("📊 测试总结:")
    print_separator()
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓" if result else "✗"
        print(f"  {status} {test_name}")
    
    print_separator()
    print(f"通过: {passed}/{total}")
    
    if passed == total:
        print_success("所有测试通过！项目配置正确。")
    elif passed >= total - 1:
        print_success("大部分测试通过，可以继续使用。")
    else:
        print_error("多个测试失败，请检查配置。")
    
    print()


if __name__ == "__main__":
    run_all_tests()
