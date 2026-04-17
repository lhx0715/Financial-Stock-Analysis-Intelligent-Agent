"""
新增功能演示脚本
展示如何使用财务指标工具和批量 PDF 加载功能
"""

import os
from dotenv import load_dotenv

load_dotenv()

from config import config
from main import (
    initialize_model,
    setup_retriever,
    create_rag_tool,
    calculate_financial_metrics,
    get_stock_price,
    initialize_search_tool,
    create_financial_agent
)
from utils import print_header, print_step, print_success, print_error, print_separator

# ======================== 功能 1: 财务指标计算 ========================
def demo_financial_metrics():
    """演示财务指标计算工具"""
    
    print_header("📊 财务指标计算工具演示")
    
    tickers = ["NVDA", "TSLA", "AAPL"]
    
    for ticker in tickers:
        print_step(1, f"计算 {ticker} 的财务指标")
        print_separator()
        
        # 直接调用财务指标工具
        result = calculate_financial_metrics(ticker)
        print(result)
        print_separator()


# ======================== 功能 2: 批量 PDF 加载 ========================
def demo_batch_pdf_loading():
    """演示批量 PDF 加载功能"""
    
    print_header("📚 批量 PDF 加载演示")
    
    # 检查文件夹是否存在
    pdf_folder = config.PDF_FOLDER
    
    if not os.path.exists(pdf_folder):
        print_step(1, f"创建 PDF 文件夹 '{pdf_folder}'")
        os.makedirs(pdf_folder, exist_ok=True)
        print_success(f"文件夹已创建: {pdf_folder}")
        print("\n请将 PDF 文件放到以下位置:")
        print(f"  {os.path.abspath(pdf_folder)}")
        print("\n支持的文件:")
        print("  ✓ research_report.pdf (研究报告)")
        print("  ✓ company_analysis.pdf (公司分析)")
        print("  ✓ market_trends.pdf (市场趋势)")
        print("  ✓ ... 任何 PDF 文件\n")
    else:
        pdf_files = list(os.listdir(pdf_folder))
        pdf_count = len([f for f in pdf_files if f.endswith('.pdf')])
        
        if pdf_count > 0:
            print_success(f"在 '{pdf_folder}' 中找到 {pdf_count} 个 PDF 文件")
            for f in pdf_files:
                if f.endswith('.pdf'):
                    print(f"  ✓ {f}")
            
            print_step(2, "加载 PDF 文件并创建向量库")
            try:
                retriever = setup_retriever(folder_path=pdf_folder)
                if retriever:
                    print_success("✓ 向量库创建成功")
                    print_success("✓ 可以开始查询研报内容")
                else:
                    print_error("✗ 向量库创建失败")
            except Exception as e:
                print_error(f"✗ 加载失败: {e}")
        else:
            print_success(f"'{pdf_folder}' 文件夹已创建，但为空")
            print("\n请添加 PDF 文件到此文件夹:")
            print(f"  位置: {os.path.abspath(pdf_folder)}")
            print("  示例: report_2024.pdf, analysis.pdf 等")


# ======================== 功能 3: 完整智能体测试 ========================
def demo_complete_agent():
    """演示完整的智能体功能（包括新工具）"""
    
    print_header("🤖 完整智能体功能演示")
    
    # 初始化
    print_step(1, "初始化 LLM 模型")
    try:
        llm = initialize_model()
        print_success("✓ LLM 初始化成功")
    except Exception as e:
        print_error(f"✗ 初始化失败: {e}")
        return
    
    # 加载 PDF（如果存在）
    print_step(2, "检查 PDF 资源")
    retriever = None
    
    if os.path.exists(config.PDF_FOLDER) and os.listdir(config.PDF_FOLDER):
        try:
            retriever = setup_retriever(folder_path=config.PDF_FOLDER)
            print_success("✓ 向量库加载成功")
        except Exception as e:
            print_error(f"✗ 向量库加载失败: {e}")
    else:
        print("ℹ 未找到 PDF 文件（可选）")
    
    # 初始化搜索工具
    print_step(3, "初始化搜索工具")
    search_tool = initialize_search_tool()
    if search_tool:
        print_success("✓ 搜索工具初始化成功")
    else:
        print("ℹ 搜索工具不可用（可选）")
    
    # 创建智能体
    print_step(4, "创建智能体")
    try:
        app = create_financial_agent(llm, retriever, search_tool)
        print_success("✓ 智能体创建成功")
    except Exception as e:
        print_error(f"✗ 智能体创建失败: {e}")
        return
    
    print_separator()
    print("\n✅ 所有组件已准备就绪！")
    print("\n现在智能体具有以下能力:")
    print("  1. 📊 get_stock_price(ticker) - 查询股票价格")
    print("  2. 💹 calculate_financial_metrics(ticker) - 计算财务指标")
    print("  3. 📄 query_research_report(query) - 搜索 PDF 研报（如果有）")
    print("  4. 🔍 tavily_search(query) - 网络搜索（如果配置）")
    print("\n可以发起以下类型的查询:")
    print("  • 分析某只股票: 'NVDA 目前的投资价值如何？'")
    print("  • 对比多只股票: 'NVDA 和 AMD，哪个更值得投资？'")
    print("  • 财务分析: '分析 TSLA 的财务指标'")
    print("  • 结合研报: '根据研报，苹果的竞争力如何？'")


# ======================== 主菜单 ========================
def main_menu():
    """主菜单"""
    print_header("🚀 LangChain 金融股票分析智能体 - 新功能演示")
    
    print("\n选择演示:")
    print("  1. 财务指标计算工具演示")
    print("  2. 批量 PDF 加载功能演示")
    print("  3. 完整智能体功能演示")
    print("  4. 全部演示")
    print("  0. 退出")
    
    choice = input("\n请输入选择 (0-4): ").strip()
    
    if choice == "1":
        demo_financial_metrics()
    elif choice == "2":
        demo_batch_pdf_loading()
    elif choice == "3":
        demo_complete_agent()
    elif choice == "4":
        demo_batch_pdf_loading()
        print("\n" + "="*50 + "\n")
        demo_financial_metrics()
        print("\n" + "="*50 + "\n")
        demo_complete_agent()
    elif choice == "0":
        print("👋 再见！")
    else:
        print("❌ 无效选择")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\n\n⚠ 演示已中止")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
