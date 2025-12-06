# 部署说明 - Deploy Interactive Web Interface

## 方法 1: Streamlit Cloud (推荐 - 免费)

Streamlit Cloud 是部署 Streamlit 应用最简单的方式，完全免费。

### 步骤：

1. **确保代码已推送到 GitHub**
   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **访问 Streamlit Cloud**
   - 打开 https://streamlit.io/cloud
   - 使用 GitHub 账号登录

3. **部署应用**
   - 点击 "New app"
   - 选择仓库：`Humphrey2887/trump`
   - Main file path: `app.py`
   - Python version: 3.9+
   - 点击 "Deploy"

4. **访问你的应用**
   - 部署完成后，你会得到一个 URL，例如：
   - `https://trump.streamlit.app`
   - 这个 URL 可以分享给任何人访问

### 优势：
- ✅ 完全免费
- ✅ 自动更新（每次 push 代码后自动重新部署）
- ✅ 无需服务器配置
- ✅ 支持自定义域名

---

## 方法 2: 本地运行

如果你想在本地运行：

```bash
# 1. 安装依赖
python -m pip install -r requirements.txt

# 2. 生成数据
python main.py

# 3. 启动应用
python -m streamlit run app.py
```

然后访问：http://localhost:8501

---

## 方法 3: 其他云平台

### Heroku
需要创建 `Procfile` 和 `runtime.txt`

### Railway
支持直接连接 GitHub 仓库

### Render
提供免费 tier，支持 Python 应用

---

## 注意事项

1. **数据文件**: `app.py` 会在首次运行时自动生成数据（如果不存在）
2. **API 限制**: FRED 数据获取可能有速率限制，建议使用缓存
3. **依赖更新**: 确保 `requirements.txt` 包含所有必需的包

