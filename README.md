# 个人助理智能体 (Personal Assistant Agent)

这是一个基于 LangChain 框架开发的个人助理智能体，集成了邮件管理、日程管理、天气查询和行程规划四大模块。

## 功能特性

*   **邮件管理**: 读取最新邮件、发送邮件、使用 LLM 智能总结邮件内容、从邮件中提取日程信息。
*   **日程管理**: 查询、创建、更新、删除 Google Calendar 日程，支持冲突检测。
*   **天气查询**: 获取指定地点的实时天气和未来 5 天的天气预报。
*   **行程规划**: 规划多种交通方式（步行、公交、驾车）的路线，并查询周边的 POI（如酒店、餐厅）。

## macOS 环境安装与配置

### 1. 克隆项目与安装依赖

打开终端 (Terminal)，执行以下命令：

```bash
# 1. (可选) 创建并激活虚拟环境
python3 -m venv venv
source venv/bin/activate

# 2. 安装依赖库
pip install -r requirements.txt
```

### 2. 配置 API 密钥

你需要配置以下 API 密钥才能正常使用所有功能。

1.  复制环境变量示例文件：
    ```bash
    cp .env.example .env
    ```
2.  使用文本编辑器打开 `.env` 文件，填入你的密钥：
    *   `DEEPSEEK_API_KEY`: 你的 DeepSeek API 密钥 (用于智能体推理)。
    *   `OPENWEATHERMAP_API_KEY`: OpenWeatherMap API 密钥 (用于天气查询)。
    *   `AMAP_API_KEY`: 高德地图 (Amap) API 密钥 (用于行程规划)。

### 3. 配置 Google 认证 (Gmail & Calendar)

1.  前往 [Google Cloud Console](https://console.cloud.google.com/)。
2.  创建一个新项目，并启用 **Gmail API** 和 **Google Calendar API**。
3.  配置 OAuth 同意屏幕 (OAuth Consent Screen)。
4.  创建 OAuth 2.0 客户端 ID (Client ID)，下载 JSON 凭证文件。
5.  将下载的文件重命名为 `credentials.json`，并将其放置在项目根目录下 (`/Users/yangjianming/Desktop/7103c/credentials.json`)。
6.  **注意**: 首次运行时，程序会打开浏览器请求授权，请登录你的 Google 账号并允许访问。

## 使用方法

在终端中运行以下命令启动智能体：

```bash
python3 main.py
```

启动后，你可以通过自然语言与智能体交互。

### 交互示例

*   **邮件**: "帮我总结一下最近的 5 封邮件。"
*   **日程**: "查看我今天的日程安排。"
*   **日程**: "明天下午 3 点帮我安排一个和团队的同步会议，持续 1 小时。"
*   **天气**: "北京现在的天气怎么样？"
*   **行程**: "帮我规划一条从北京西站到故宫的公交路线。"
*   **周边**: "帮我找一下故宫附近的评分高的酒店。"

## 日志

程序运行过程中会输出详细的日志信息，包括用户的输入、智能体的思考过程（调用了哪些工具）以及最终的回复。

## 常见问题

*   **依赖安装失败**: 请确保你使用的是 Python 3.x，并且网络连接正常。
*   **API 调用失败**: 请检查 `.env` 文件中的密钥是否正确，以及对应的 API 服务是否已启用。
*   **Google 认证失败**: 请检查 `credentials.json` 是否存在，以及重定向 URI 是否配置正确 (通常为 `http://localhost:0` 用于本地测试)。
