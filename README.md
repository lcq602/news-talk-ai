# NewsTalk AI

> Read the news. Talk with AI. Improve your English.

NewsTalk AI 帮助用户通过阅读英文文章，与 AI 讨论文章主题，同时得到详细、准确、可理解的英语表达纠错。

## ✅ Python MVP（已提交代码，待配置自己的模型 API 实测）

第一版只提供：**内置示例或粘贴英文文章 + 简单网页 + OpenAI 兼容接口 + AI 英语教练全面纠错**。

- **后端**：Python 3.11 + FastAPI + httpx，使用 uv 管理依赖
- **前端**：纯 HTML/CSS/JS，无需 Node.js
- **文章**：[content/article.md](content/article.md)（原创虚构练习材料，不是真实新闻）
- **AI 角色提示词**：[prompts/english_tutor.md](prompts/english_tutor.md)
- **详细运行与验收说明**：[docs/06-python-mvp.md](docs/06-python-mvp.md)
- **v0.2 测试报告**：[docs/07-mvp-v02-test-report.md](docs/07-mvp-v02-test-report.md)

### Windows 运行

```powershell
git clone https://github.com/lcq602/news-talk-ai.git
cd news-talk-ai
Copy-Item .env.example .env
# 在 .env 中填写 OPENAI_BASE_URL、OPENAI_API_KEY、OPENAI_MODEL
uv sync
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

浏览器访问 **http://127.0.0.1:8000**。左侧可选「内置示例」或「粘贴英文文章」。粘贴正文（不是网址，最多 12,000 字符），点击「开始对话」，教练会根据这篇文章提问和纠错。练习中不能切换文章；要换文章，先点「新对话」。

自定义文章仅存于当前服务会话的内存中，结束会话或重启服务会清除。开始练习后，正文和对话会发送到你配置的模型提供商，请勿粘贴敏感内容。这个版本不自动下载新闻。

没配置模型也能打开页面，查看固定的纠错示例；正式对话需要自己的模型配置。回答一轮后可以点「复盘」查看润色和改错记录，并下载纯文本。点「新对话」仍可下载上一轮复盘，开始下一篇会清空上一轮。默认在当前标签页保留文章、回答草稿和复盘，刷新后可继续；共享电脑可取消勾选，清除这份浏览器缓存。服务重启会结束原模型会话，但已显示的复盘仍可下载。 同一条回答如果已被服务处理但浏览器没收到，用原文重试会取回已有结果，不会再调用一次模型。练习上限为 30 轮，页面会显示当前进度。

对模型指出的语言错误，可以点「收藏」。错句本只在本浏览器保存你主动选择的条目，不需要模型或登录；先自己改，再展开看参考写法，也可以移除不需要的条目。

在另一个终端执行 `uv run pytest -q` 测试（测试使用模拟模型，不需要真实 API key）。

`.env` 不可提交到 GitHub。模型服务要求兼容 `POST /chat/completions`。这版为**单机内存会话**，无登录与生产级限流，请勿公开部署到互联网。无流式输出、无数据库、无新闻抓取。尚未在真实第三方模型上进行端到端测试。

### MVP v0.2 新能力

1. **纠错评测集**：41 条标注样例（10 条完全正确），区分真实错误与可选风格建议。用 `uv run python -m scripts.evaluate_tutor --limit 5` 对真实模型进行小规模抽样（按模型 API 计费）。
2. **重复错误巩固**：同一会话内，明确错误类别在不同回答轮次重复至少两次，下一轮通过系统提示安排短句练习；仅为类别统计，不保证每次模型判断都正确。
3. **先理解再讨论**：前两轮检查文章事实理解，接着引导观点表达和举例；不把两轮当成真正通过水平评测。

v0.2 报告记录了 **16 项自动化测试**（模拟模型和 HTTP 契约，**不代表真实 AI 纠错质量已经验证**）。详见 [v0.2 测试记录](docs/07-mvp-v02-test-report.md)。

### 英语纠错策略

每轮会针对**拼写、语法、用词、自然度、标点与表达清晰度**检查所有明确且有学习价值的问题，输出逐条中文解释、完整英文润色句、话题回应和下一问。真正没有明显错误时不为了填满列表而虚构纠错；自然度建议也不能混同为语法错误。具体行为见 [Tutor Prompt](prompts/english_tutor.md)。

## 远期规划（不是本次 MVP 功能）

新闻发现 → 授权文章阅读 → AI 讨论 → 纠错 → 单词收藏 → 间隔复习。新闻正文用于转载或交给 AI 处理前必须确认相应许可。

## 文档导航

| 文档 | 内容 |
|---|---|
| [00-产品愿景与范围](docs/00-product-vision.md) | 定位与目标 |
| [01-调研与来源合规](docs/01-research-and-sources.md) | 教学研究与新闻版权 |
| [02-产品需求 PRD](docs/02-prd.md) | 产品需求及验收 |
| [03-用户流程与 AI 教学](docs/03-user-flows-and-ai-tutor.md) | 学习流程和对话策略 |
| [04-技术架构](docs/04-technical-design.md) | 未来架构参考 |
| [05-里程碑与验证](docs/05-roadmap-and-validation.md) | 迭代计划 |
| [06-Python MVP](docs/06-python-mvp.md) | v0.1 基础运行说明 |
| [07-MVP v0.2 测试记录](docs/07-mvp-v02-test-report.md) | **当前版本：学习阶段、重复错误训练、评测集及限制** |

最后更新：2026-11-12
