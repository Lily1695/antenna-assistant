# 天线科研双核助手 - 永久部署指南

为了让您和您的朋友能够永久访问此工具，建议使用 **Streamlit Cloud** 进行部署。这是目前最简单、稳定且免费的方案。

## 方案一：使用 Streamlit Cloud (推荐)

### 第一步：准备代码
1. 在您的 [GitHub](https://github.com/) 上创建一个新的私有或公开仓库（例如命名为 `antenna-assistant`）。
2. 将本项目文件夹中的所有文件上传到该仓库：
   - `app.py` (主程序)
   - `literature_module.py` (文献模块)
   - `data_module.py` (数据模块)
   - `requirements.txt` (依赖清单)

### 第二步：部署到 Streamlit Cloud
1. 访问 [Streamlit Cloud](https://share.streamlit.io/) 并使用 GitHub 账号登录。
2. 点击 **"New app"**。
3. 选择您刚才创建的仓库、分支（通常是 `main`）以及主文件 `app.py`。
4. **关键步骤：配置 AI 密钥**
   - 在部署页面的右下角点击 **"Advanced settings..."**。
   - 在 **"Secrets"** 框中输入您的 OpenAI API Key（用于文献提取功能）：
     ```toml
     OPENAI_API_KEY = "您的密钥"
     ```
5. 点击 **"Deploy!"**。几分钟后，您将获得一个形如 `https://xxx.streamlit.app` 的永久链接。

---

## 方案二：部署在自己的云服务器 (VPS)

如果您有自己的服务器（如阿里云、腾讯云），可以按以下步骤操作：

1. **安装环境**：
   ```bash
   sudo apt update
   sudo apt install python3-pip
   ```
2. **上传代码并安装依赖**：
   ```bash
   pip install -r requirements.txt
   ```
3. **设置环境变量**：
   ```bash
   export OPENAI_API_KEY='您的密钥'
   ```
4. **后台运行服务**：
   ```bash
   nohup streamlit run app.py --server.port 80 &
   ```

---

## 注意事项
- **API Key**：文献提取功能依赖 OpenAI 接口。如果您没有 Key，该模块将无法正常工作。
- **安全性**：如果部署在公网，请确保不要在代码中硬编码您的 API Key，务必使用环境变量或 Streamlit Secrets。
