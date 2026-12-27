# 用 Codex CLI 运行原调度器

此入口适用于已经安装 Codex CLI 且允许使用对应 ChatGPT 账号的环境。它通过原有 worker_runner.py 接收提示与结构化报告，保留原调度、自动补题和五关流程。它不会读取、迁移或保存本地登录凭据。登录及可用模型由 Codex CLI 和账号管理。

## 先验证云端能否推理

在目标环境的项目根目录运行以下命令。第二行会调用一次真实模型，只发送一道算术题。脚本要求在只读模式下得到正确的结构化响应。

```bash
codex login status
python -B autoresearch/codex_autopilot.py check
```

单有登录标记不能证明账号仍可用。若 CLI 返回认证失效，请在允许登录的环境由本人使用 Codex 官方登录界面重新授权。在托管环境中如不支持交互登录，改用能运行已授权 Codex CLI 的持续在线主机。请勿在对话或项目中粘贴密钥、登录码或会话文件。

## 准备独立队列

只有新建独立队列时才运行下列初始化命令。目标目录必须尚不存在。已有生产环境请保留自己的注册表和历史。初始化会复制调度代码、提示、模板和运行依赖清单，生成一个空注册表。它不会导入旧稿、论文审稿记录或已完成项目，代码副本与原目录独立。

```bash
python -B autoresearch/codex_autopilot.py prepare /path/to/new-portfolio --jobs 20
cd /path/to/new-portfolio
python -B autoresearch/ar.py status
```

在新的机器上先按 requirements.txt 安装依赖，完整论文流程还需可用的 LaTeX 等工具。真实项目运行会占用账号额度，并可能调用文献检索。组合配置采用 `model_policy.py`，普通工作使用 GPT-6.3 Astra，首审使用 GPT-6.2 Astra，二审使用 GPT-6.3 Astra。会话队列的冷审仍须独立专席和真实回执。以下独立 CLI 示例不能代替会话队列的审核记录。

## 启动和查看

先限定为一次调度任务，确认真实选题及联网条件。每次启动会先向两个角色各发一道算术题，任何一个失败都不会启动调度器。预检不验证所有推理档位、网络访问、工具或长任务预算。

```bash
python -B autoresearch/codex_autopilot.py run --portfolio-models --jobs 1 --max-launches 1 --poll 5
```

需要常驻时在持续在线主机上用进程管理器托管下面第一行。在另一个终端用第二行检查。进程的正常终止使用 SIGTERM 或 Ctrl+C。调度器以 CLI 并发数和注册表 max_jobs 的较小值作为上限。空闲时仍轮询，运行期间不会自动上传或投稿。

```bash
python -B autoresearch/codex_autopilot.py run --portfolio-models --jobs 20 --forever
python -B autoresearch/ar.py status
```

运行日志和失败原因见 autoresearch/usage_log.jsonl、autoresearch/autopilot*.log 及各项目目录。--forever 无法阻止云主机休眠，也不提供断电重启。运行中若授权到期，请暂停调度、重新授权并检查受影响项目的状态再重启。使用旧工作站原有代码时，须确保版本包含本仓库的 Linux 调度与 worker_runner 支持。
