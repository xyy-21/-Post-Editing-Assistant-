# 译后编辑助手（Post-Editing Assistant）

面向机器翻译译后编辑场景的辅助工具：输入原文、机器译文和术语表，自动检出术语不一致、数字/专名错漏，并借助 DeepSeek 给出语义与风格层面的润色建议。采用「规则层 + 大模型层」双层检查架构。

> **在线演示**：https://post-editing-assistant.app.workbuddy.host/?sharecode=7LW5OKQDWK

## 功能

1. **术语一致性检查**：源术语出现在原文中却未按术语表译法翻译、或译文出现多种译法时提示。术语表每行格式：`源术语, 目标译法, 备选译法1|备选译法2`。
2. **数字与专名校验**：比对原文与译文中的数字、年份和英文专有名词，发现疑似漏译或误译。
3. **AI 润色建议**：调用 DeepSeek API，从语义准确性、表达流畅度、语体一致性三方面给出建议（不整段重写）。规则层完全在浏览器本地运行，AI 层为可选增强。

## 两种使用方式

### 方式一：单文件 HTML（推荐，零依赖）

直接双击 `译后编辑助手.html` 用浏览器打开即可使用，无需安装任何环境。规则层检查全部在浏览器本地完成；如需 AI 润色，在页面「AI 润色设置」中填入自己的 DeepSeek API Key（仅保存在本机浏览器）。

该文件也可作为静态站点直接部署到 GitHub Pages、Vercel、Netlify 等平台。

### 方式二：Flask 本地服务（完整源码版）

环境：Python 3.8+

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 API Key（可选，不配置则只运行规则层）
cp .env.example .env
# 编辑 .env，把 DEEPSEEK_API_KEY 改成你的密钥

# 3. 启动
python app.py
```

浏览器打开 http://127.0.0.1:5000 。此方式的 AI Key 从服务端环境变量读取，不会下发到前端。

## 项目结构

```
post-editing-assistant/
├── app.py                    # Flask 入口：页面路由与检查接口
├── checker/
│   ├── __init__.py
│   ├── terminology.py        # 术语一致性检查
│   ├── consistency.py        # 数字与专名校验
│   └── ai_review.py          # DeepSeek AI 润色建议
├── static/
│   ├── index.html            # 页面结构
│   ├── style.css             # 样式
│   └── main.js               # 交互与结果渲染
├── 译后编辑助手.html          # 自包含单文件版（双击即用，推荐）
├── index.html                # 单文件版副本（静态站点入口）
├── deploy/index.html         # 已上线版本的部署副本
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## API 接口

`POST /api/check`

请求体：

```json
{
  "source": "原文",
  "target": "机器译文",
  "glossary": "术语表文本",
  "use_ai": true
}
```

响应体包含 `count`、`summary`（error/warning/info 计数）和 `issues`（问题列表）。

## 部署说明

- 静态版：把 `index.html`（或 `译后编辑助手.html` 改名）放到 GitHub Pages / Vercel / Netlify 即可。
- 完整版：后端部署到 PythonAnywhere / Render 免费层，设置环境变量 `DEEPSEEK_API_KEY` 与 `PORT`，启动命令 `python app.py`，监听 `0.0.0.0`。
- API Key 不要写死在前端或提交到公开仓库。单文件版由使用者自行在本地填入 Key；服务端版从环境变量读取。

## 安全提示

- 仓库中不含 `.env`（仅有 `.env.example` 模板），不会泄露密钥。
- 单文件版中用户填写的 API Key 只保存在其本机浏览器 localStorage。

## License

课程项目作业，仅供学习交流。
