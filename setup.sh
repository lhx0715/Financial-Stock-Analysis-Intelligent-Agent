#!/bin/bash
# Linux/macOS 项目初始化脚本
# 自动安装依赖并验证配置

echo ""
echo "========================================"
echo "金融股票分析智能体 - 项目初始化"
echo "========================================"
echo ""

# 检查 Python 是否安装
if ! command -v python3 &> /dev/null; then
    echo "[错误] Python 3 未找到，请先安装 Python 3.8+"
    exit 1
fi

echo "[1] 检查 Python 版本..."
python3 --version

# 创建虚拟环境（可选）
echo ""
echo "[2] 是否创建虚拟环境? (y/n, 默认: n)"
read -p "输入选择: " CREATE_VENV

if [[ "$CREATE_VENV" == "y" || "$CREATE_VENV" == "Y" ]]; then
    echo "创建虚拟环境 'venv'..."
    python3 -m venv venv
    source venv/bin/activate
    echo "虚拟环境已激活"
fi

# 安装依赖
echo ""
echo "[3] 安装项目依赖..."
pip install -r requirements.txt

# 验证配置
echo ""
echo "[4] 验证配置..."
python3 -c "from config import config; config.validate()" 2>/dev/null || {
    echo "[警告] 配置验证失败"
    echo "请确保 .env 文件中的 API 密钥已正确设置"
}

# 提示用户
echo ""
echo "========================================"
echo "初始化完成！"
echo "========================================"
echo ""
echo "下一步:"
echo "1. 编辑 .env 文件，填入您的 API 密钥"
echo "2. [可选] 将 PDF 研报放在项目根目录，命名为 'research_report.pdf'"
echo "3. 运行: python3 main.py"
echo ""
