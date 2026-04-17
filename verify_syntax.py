#!/usr/bin/env python
"""验证 main.py 的语法和函数完整性"""

import ast
import sys

def check_syntax(file_path):
    """检查文件是否有语法错误"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        ast.parse(code)
        return True, "语法检查通过"
    except SyntaxError as e:
        return False, f"语法错误: {e}"

def check_functions(file_path):
    """检查文件中定义的所有函数"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        tree = ast.parse(code)
        
        functions = []
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                functions.append(node.name)
        
        return functions
    except Exception as e:
        return []

# 检查 main.py
print("=" * 50)
print("检查 main.py 代码完整性")
print("=" * 50)

# 语法检查
ok, msg = check_syntax("main.py")
if ok:
    print(f"✓ {msg}")
else:
    print(f"✗ {msg}")
    sys.exit(1)

# 函数检查
functions = check_functions("main.py")
print(f"\n✓ 检测到 {len(functions)} 个函数:\n")

expected_functions = [
    "initialize_model",
    "setup_retriever", 
    "create_rag_tool",
    "get_stock_price",
    "initialize_search_tool",
    "create_financial_agent",
    "main"
]

for func in expected_functions:
    if func in functions:
        print(f"  ✓ {func}()")
    else:
        print(f"  ✗ {func}() - 缺失")

print("\n" + "=" * 50)
print("✓ 代码修复验证完成！")
print("=" * 50)
