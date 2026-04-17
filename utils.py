"""
辅助函数和工具模块
"""

import os
import json
from typing import Optional, List, Dict, Any
from datetime import datetime


def print_header(title: str, width: int = 50):
    """打印标题header"""
    print("=" * width)
    print(title.center(width))
    print("=" * width)


def print_step(step_num: int, title: str):
    """打印步骤标题"""
    print(f"\n[{step_num}] {title}...")


def print_success(message: str):
    """打印成功信息"""
    print(f"✓ {message}")


def print_warning(message: str):
    """打印警告信息"""
    print(f"⚠ {message}")


def print_error(message: str):
    """打印错误信息"""
    print(f"✗ {message}")


def print_info(message: str):
    """打印信息"""
    print(f"ℹ {message}")


def print_separator(char: str = "-", width: int = 50):
    """打印分隔线"""
    print(char * width)


def save_conversation(query: str, response: str, filename: str = "conversation_log.json"):
    """
    保存对话记录
    
    Args:
        query: 用户查询
        response: AI 回应
        filename: 日志文件名
    """
    try:
        # 读取现有日志
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                logs = json.load(f)
        else:
            logs = []
        
        # 添加新记录
        logs.append({
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "response": response
        })
        
        # 保存日志
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(logs, f, ensure_ascii=False, indent=2)
            
    except Exception as e:
        print_warning(f"保存对话记录失败: {e}")


def format_response(response: str, max_lines: int = 50) -> str:
    """
    格式化回应，限制输出行数
    
    Args:
        response: 原始回应
        max_lines: 最大行数
        
    Returns:
        格式化后的回应
    """
    lines = response.split('\n')
    
    if len(lines) > max_lines:
        return '\n'.join(lines[:max_lines]) + f"\n... (还有 {len(lines) - max_lines} 行)"
    
    return response


def validate_pdf_exists(pdf_path: str) -> bool:
    """
    验证 PDF 文件是否存在
    
    Args:
        pdf_path: PDF 文件路径
        
    Returns:
        bool: 文件是否存在
    """
    if os.path.exists(pdf_path):
        return True
    
    return False


def get_file_size(filepath: str) -> str:
    """
    获取文件大小（格式化）
    
    Args:
        filepath: 文件路径
        
    Returns:
        str: 格式化的文件大小
    """
    if not os.path.exists(filepath):
        return "文件不存在"
    
    size = os.path.getsize(filepath)
    
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    
    return f"{size:.2f} TB"


class OutputFormatter:
    """输出格式化器"""
    
    @staticmethod
    def format_stock_info(ticker: str, price: float, prev_close: float, 
                         market_cap: str, pe_ratio: float) -> str:
        """格式化股票信息"""
        change = ((price - prev_close) / prev_close * 100) if prev_close else 0
        change_arrow = "📈" if change >= 0 else "📉"
        
        return f"""
{change_arrow} 股票代码: {ticker}
  当前价格: ${price:.2f}
  涨跌幅: {change:+.2f}%
  前收价: ${prev_close}
  市值: {market_cap}
  市盈率: {pe_ratio}
"""
    
    @staticmethod
    def format_document_chunk(content: str, source: str = "", page: int = 0) -> str:
        """格式化文档片段"""
        header = f"📄 来源: {source}" if source else "📄 文档内容"
        if page > 0:
            header += f" (第 {page} 页)"
        
        return f"""{header}
{'-' * 40}
{content}
"""
    
    @staticmethod
    def format_search_result(title: str, url: str, content: str) -> str:
        """格式化搜索结果"""
        return f"""
🔗 {title}
   URL: {url}
   内容: {content[:200]}...
"""


def batch_process_queries(queries: List[str]) -> List[Dict[str, Any]]:
    """
    批处理多个查询（用于扩展）
    
    Args:
        queries: 查询列表
        
    Returns:
        处理结果列表
    """
    results = []
    for query in queries:
        results.append({
            "query": query,
            "status": "pending",
            "response": None
        })
    
    return results
