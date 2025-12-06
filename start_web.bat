@echo off
chcp 65001 >nul
echo ========================================
echo 正在生成数据文件...
echo ========================================
python main.py
if errorlevel 1 (
    echo 错误: 模型训练失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo 正在启动 Web 界面...
echo ========================================
echo.
echo 浏览器将自动打开
echo 如果没有自动打开，请手动访问: http://localhost:8501
echo.
echo 按 Ctrl+C 停止服务器
echo.

python -m streamlit run app.py --server.headless false
