# GitHub Actions 每日简报 / Daily briefing setup

本仓库用 GitHub Actions 每天生成 AI、科技与财经简报，并发布到 GitHub Pages。不需要在自己的电脑上安装 Horizon。密钥只放在仓库 Secrets 里，不要写进任何文件或提交到 Git。

This fork publishes an AI, technology, and finance briefing with GitHub Actions and GitHub Pages. Put credentials in repository Secrets only. Do not commit them.

稳定入口 / Stable URL:

https://zhichaolin24-commits.github.io/Horizon/

中文稿件的 Jekyll 路径通常是 `/YYYY/MM/DD/summary-zh.html`，英文稿是 `summary-en.html`。首页列表是固定入口。第一次成功发布之前，这个地址会是 404。

## 1. 合并并启用 Actions

定时任务只在**默认分支 `main`** 上触发。请先合并启用 `.github/workflows/daily-summary.yml` 的 PR。

1. 打开仓库 **Settings → Actions → General**。
2. **Actions permissions** 选 **Allow all actions and reusable workflows**。
3. **Workflow permissions** 选 **Read and write permissions**。每日任务要用内置 `GITHUB_TOKEN` 推送 `gh-pages`。
4. 打开 **Actions** 页。如果 GitHub 因为这是 fork 而暂停了工作流，点 **Enable workflow** / **I understand my workflows, go ahead and enable them**，确认 **Daily Horizon Summary** 已启用。

`deploy-docs.yml` 只在文档变更时更新 Pages，不负责生成简报。两个工作流共用并发组 `gh-pages-publish`，避免同时写 `gh-pages`。

## 2. 添加 Secrets

路径：**Settings → Secrets and variables → Actions → New repository secret**。

名称必须与下表一致。工作流会把它们映射成环境变量；`data/config.github.json` 只记录变量名，不记录值。

| Secret | 是否必须 | 作用 |
| --- | --- | --- |
| `DEEPSEEK_API_KEY` | 必须 | `ai.provider` 为 `deepseek`，`ai.api_key_env` 为 `DEEPSEEK_API_KEY`。没有它，`uv run horizon --hours 24` 会在调用模型时失败。 |
| `LWN_KEY` | 可选 | RSS「LWN.net」的地址是 `https://lwn.net/headlines/full_text?key=${LWN_KEY}`。这是 LWN 付费全文订阅的 key。不设置时，这一条源抓取失败，其他源继续，任务不会因此中断。不用 LWN 就不要创建这个 Secret。 |
| `HORIZON_WEBHOOK_URL` | 可选 | `webhook.url_env`。当前模板是飞书交互卡片，只推送中文简报。不设置时 Horizon 跳过通知，Pages 发布仍然继续。 |

不需要自己创建名为 `GITHUB_TOKEN` 的 Secret。工作流使用 Actions 自带的 `secrets.GITHUB_TOKEN`，只为了提高 GitHub API 限额并推送 `gh-pages`。

当前配置没有引用 `OPENAI_API_KEY`、`ANTHROPIC_API_KEY`、`GOOGLE_API_KEY`、`APIFY_TOKEN` 或邮件密码。换提供商或打开 Twitter / 邮件后，再按新的 `api_key_env` / `url_env` 增加同名 Secret，并同步修改工作流 `env`。

## 3. 打开 GitHub Pages

`gh-pages` 分支在**第一次成功的每日任务**之后才会出现。

1. **Settings → Pages**。
2. **Build and deployment** 的 Source 选 **Deploy from a branch**。
3. Branch 选 **`gh-pages`**，文件夹选 **`/ (root)`**，保存。
4. 等站点状态变成已发布。主题和 `baseurl: "/Horizon"` 来自 `docs/_config.yml`，所以站点在 `/Horizon/` 而不是用户主页根路径。

工作流把 `./docs` 发布到 `gh-pages`，并设置 `keep_files: true`，已有稿件不会被清掉。`docs/summaries/` 里的 `horizon-*.md` 只给下一次运行做历史检索，Jekyll 构建时会排除这个目录。

## 4. 手动跑一次

1. 确认 `DEEPSEEK_API_KEY` 已保存。
2. 打开 **Actions → Daily Horizon Summary → Run workflow**。
3. Branch 选 **`main`**（合并前也可以选包含该工作流的分支做一次试跑），点击 **Run workflow**。
4. 打开这一次运行的日志，确认 **Run Horizon** 没有因缺少密钥失败，且 **Deploy to GitHub Pages** 成功。
5. 刷新 https://zhichaolin24-commits.github.io/Horizon/ 。首页「每日速递」里应出现当天的中文和英文链接。

计划任务 cron 是 `0 1 * * *`，即 **01:00 UTC = 09:00 Asia/Shanghai**（中国没有夏令时）。GitHub 在负载高时可能晚几分钟到几小时才真正开始；以 Actions 日志里的开始时间为准。定时只在工作流位于默认分支 `main` 之后生效。

## 5. 这次简报覆盖什么

`data/config.github.json` 仍由工作流复制为 `data/config.json` 后执行。画像是 `tech-news`、`tech-blog`、`ai-creator`、`finance-news`。

保留并加强了 AI / LLM / 开源 / 科技 / 财经来源，包括 Karpathy、vLLM、SGLang、Triton、llama.cpp、Ollama、Transformers、Hacker News、MachineLearning、LocalLLaMA、OpenAI、Google AI、DeepMind、量子位、新智元、Hugging Face、Simon Willison、GitHub Trending、Semianalysis、CNBC Finance、Bloomberg Markets、华尔街见闻，以及科技频道 Telegram `@zaihuapd`。

仓库里原先没有生活方式或时政源需要删除。LWN 全文仍是可选的 Linux / 内核科技源，见上一节的 `LWN_KEY`。

输出语言是中文和英文。飞书 webhook 只在设置了 `HORIZON_WEBHOOK_URL` 时发送中文摘要。
