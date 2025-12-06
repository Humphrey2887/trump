"""
快速启动脚本 - 生成数据并启动 Web 界面
"""
import subprocess
import sys
import os

def main():
    print("=" * 60)
    print("US Energy Forecast - 快速启动")
    print("=" * 60)
    
    # 检查数据文件是否存在
    if not (os.path.exists('historical_data.csv') and os.path.exists('future_predictions.csv')):
        print("\n[步骤 1] 生成数据文件...")
        print("-" * 60)
        try:
            # 运行 main.py
            result = subprocess.run([sys.executable, 'main.py'], 
                                  capture_output=True, 
                                  text=True,
                                  encoding='utf-8')
            if result.returncode == 0:
                print("✓ 数据生成成功")
                if result.stdout:
                    print(result.stdout)
            else:
                print("✗ 数据生成失败")
                if result.stderr:
                    print(result.stderr)
                # 即使失败也继续，让 Streamlit 显示错误
        except Exception as e:
            print(f"✗ 运行出错: {e}")
    else:
        print("\n✓ 数据文件已存在，跳过生成步骤")
    
    print("\n[步骤 2] 启动 Web 界面...")
    print("-" * 60)
    print("\n浏览器将自动打开 http://localhost:8501")
    print("按 Ctrl+C 停止服务器\n")
    
    # 启动 Streamlit
    try:
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', 'app.py', '--server.headless', 'false'])
    except KeyboardInterrupt:
        print("\n\n服务器已停止")
    except Exception as e:
        print(f"\n✗ 启动失败: {e}")

if __name__ == "__main__":
    main()

