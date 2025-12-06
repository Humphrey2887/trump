@echo off
chcp 65001 >nul
title US Energy Forecast - Web Interface
color 0A

REM 切换到脚本所在目录
cd /d "%~dp0"

echo.
echo ============================================
echo   US Energy Forecast - Trump 2.0 Scenario
echo ============================================
echo.
echo 当前目录: %CD%
echo.

REM 检查 Python 是否可用
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

echo [检查] Python 环境正常
echo.

REM 检查 requirements.txt 是否存在
if not exist "requirements.txt" (
    echo [错误] 未找到 requirements.txt 文件
    echo 请确保在项目目录中运行此脚本
    echo 当前目录: %CD%
    pause
    exit /b 1
)

REM 检查并安装依赖
echo [步骤 1/3] 检查并安装依赖包...
echo.
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt
if errorlevel 1 (
    echo [警告] 部分依赖安装可能失败，但将继续尝试
    echo.
) else (
    echo [步骤 1/3] 依赖安装完成
    echo.
)

REM 检查并生成数据
if not exist "historical_data.csv" (
    echo [步骤 2/3] 正在生成数据文件...
    echo.
    python main.py
    echo.
    if errorlevel 1 (
        echo [警告] 数据生成可能有问题，但将继续启动 Web 界面
        echo Web 界面将尝试自动生成数据
        echo.
    ) else (
        echo [步骤 2/3] 数据生成完成！
        echo.
    )
) else (
    echo [步骤 2/3] 数据文件已存在，跳过生成
    echo.
)

echo [步骤 3/3] 正在启动 Web 界面...
echo.
echo ============================================
echo   浏览器将自动打开
echo   地址: http://localhost:8501
echo ============================================
echo.
echo 提示: 按 Ctrl+C 可以停止服务器
echo 如果浏览器没有自动打开，请手动访问上述地址
echo.
echo 正在启动，请稍候...
echo.

REM 使用 python -m streamlit 方式启动
python -m streamlit run app.py --server.headless false

pause
