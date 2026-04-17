"""
项目配置文件
集中管理所有配置参数
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class Config:
    """基础配置"""
    
    # ======================== API 密钥 ========================
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
    LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
    
    # ======================== LangSmith 追踪 ========================
    LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
    LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "Stock_Agent_2026")
    
    # ======================== 模型配置 ========================
    MODEL_NAME = "gpt-3.5-turbo"  # 可选: gpt-4, gpt-3.5-turbo
    MODEL_TEMPERATURE = 0.7        # 0.0-1.0, 越低越确定
    
    # ======================== RAG 文本切分配置 ========================
    PDF_PATH = "research_report.pdf"                  # 单个 PDF 路径（兼容旧方式）
    PDF_FOLDER = "research_reports"                   # PDF 文件夹路径
    CHUNK_SIZE = 600                                  # 每个文本块的大小
    CHUNK_OVERLAP = 60                                # 文本块之间的重叠
    CHROMA_DB_PATH = "./chroma_db"                    # 向量数据库路径
    CHROMA_COLLECTION_NAME = "financial_reports"
    ENABLE_BATCH_PDF_LOADING = True                   # 是否启用文件夹批量加载
    
    # ======================== 检索配置 ========================
    RETRIEVER_SEARCH_TYPE = "similarity"  # 搜索类型
    RETRIEVER_K = 3                       # 返回最相关的 K 个结果
    
    # ======================== 搜索工具配置 ========================
    TAVILY_MAX_RESULTS = 3  # 每次搜索的最大结果数
    
    # ======================== 智能体配置 ========================
    AGENT_MAX_ITERATIONS = 10  # 最大迭代次数
    AGENT_VERBOSE = True        # 是否显示详细日志
    
    @staticmethod
    def validate():
        """验证必需的配置"""
        if not Config.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY 未设置，请检查 .env 文件")
        
        if Config.LANGCHAIN_TRACING_V2 and not Config.LANGCHAIN_API_KEY:
            print("警告: LangSmith 追踪已启用但 LANGCHAIN_API_KEY 未设置")
        
        if not Config.TAVILY_API_KEY:
            print("警告: TAVILY_API_KEY 未设置，搜索功能将不可用")


# 不同环境的配置
class DevelopmentConfig(Config):
    """开发环境配置"""
    AGENT_VERBOSE = True
    MODEL_TEMPERATURE = 0.7


class ProductionConfig(Config):
    """生产环境配置"""
    MODEL_TEMPERATURE = 0.3
    AGENT_VERBOSE = False


class TestConfig(Config):
    """测试环境配置"""
    AGENT_VERBOSE = True
    AGENT_MAX_ITERATIONS = 5
    RETRIEVER_K = 1


# 根据环境变量选择配置
def get_config():
    """获取当前环境的配置"""
    env = os.getenv("ENVIRONMENT", "development").lower()
    
    configs = {
        "development": DevelopmentConfig,
        "production": ProductionConfig,
        "test": TestConfig,
    }
    
    return configs.get(env, DevelopmentConfig)


# 主配置对象
config = get_config()
