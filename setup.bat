@echo off
REM Windows 项目初始化脚本
REM 自动安装依赖并验证配置

echo.
echo ========================================
echo 金融股票分析智能体 - 项目初始化
echo ========================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] Python 未找到，请先安装 Python 3.8+
    pause
    exit /b 1
)

echo [1] 检查 Python 版本...
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo     版本: %PYTHON_VERSION%

REM 创建虚拟环境（可选）
echo.
echo [2] 是否创建虚拟环境? (y/n, 默认: n)
set /p CREATE_VENV=输入选择: 
if /i "%CREATE_VENV%"=="y" (
    echo 创建虚拟环境 'venv'...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo 虚拟环境已激活
)

REM 安装依赖
echo.
echo [3] 安装项目依赖...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [警告] 依赖安装失败，请检查网络连接
)

REM 验证配置
echo.
echo [4] 验证配置...
python -c "from config import config; config.validate()" 2>nul
if %errorlevel% neq 0 (
    echo [警告] 配置验证失败
    echo 请确保 .env 文件中的 API 密钥已正确设置
)

REM 提示用户
echo.
echo ========================================
echo 初始化完成！
echo ========================================
echo.
echo 下一步:
echo 1. 编辑 .env 文件，填入您的 API 密钥
echo 2. [可选] 将 PDF 研报放在项目根目录，命名为 'research_report.pdf'
echo 3. 运行: python main.py
echo.
pause
