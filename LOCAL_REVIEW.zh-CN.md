# 本地安装与离线审核

使用 Linux 或 WSL2 和 Python 3.11 以上版本。调度依赖 Linux 的进程标识和文件锁。源码和私有档案请放在不同目录。先检查下载文件，再使用仓库里的只读审核工具，整个过程无需登录或启动模型。

## 核验下载包

在仓库根目录打开 Bash。将下载的 ZIP 和同名 .sha256 文件放入同一目录。以下示例把唯一一份最终包解压到新目录。检查运行中快照时可把 final 换成 snapshot。

```bash
set -euo pipefail
umask 077
python3 -m venv .venv
PY="$PWD/.venv/bin/python"
"$PY" -m pip install -r requirements.txt
DL="$HOME/Downloads"
ARCHIVES=("$DL"/worker-records-final-*.zip)
test "${#ARCHIVES[@]}" = 1 && test -f "${ARCHIVES[0]}" || exit 1
ZIP="${ARCHIVES[0]}"
(cd "$DL" && sha256sum -c "$(basename "$ZIP").sha256")
EVIDENCE=$(mktemp -d "$HOME/worker-records-XXXXXXXX")
unzip -q "$ZIP" -d "$EVIDENCE"
"$PY" -B scripts/audit_worker_records.py "$EVIDENCE"
printf '%s\n' "$EVIDENCE"
```

审核程序逐文件核对清单，检查 SQLite 完整性、工单和项目计数，重新核对独立 CLI 冷审的模型、线程、交付字节摘要及归属。它只读档案，不执行包内代码。外部校验值请与交付时提供的值核对。哈希校验不能证明数学结论成立。

- `summary.json` 中的 `final` 区分收尾包和运行中快照。过期、止损、政策等待、待作者确认都保留原状态。
- `projects.csv` 可按项目和母题定位成果。进入对应的 runs 目录阅读证明、反例、审稿意见及抗压清单，再用 `tickets.csv` 与 `workers.csv` 对照工单和交付。模型请求字段仅说明请求，独立回执单列。
- 档案含未公开稿件。保留暂停标志，勿将历史数据库当作新引擎的初始队列。原始记录中的绝对路径只用于追溯。需要复算脚本时先查看内容和依赖，单独使用隔离环境。

## 单独安装引擎并测试空队列

以下测试使用新目录，无需登录。它不处理下载档案，不选题。实际科研另需 Codex CLI、模型权限、论文编译和数值工具。

```bash
ENGINE="$HOME/math-engine"
"$PY" -B autoresearch/codex_autopilot.py prepare "$ENGINE" --jobs 20
"$PY" -B autoresearch/session_cycle.py status --engine "$ENGINE" --board
"$PY" -B autoresearch/session_cycle.py run --engine "$ENGINE" --jobs 20 --existing-only
"$PY" -B autoresearch/codex_queue.py --engine "$ENGINE" --audit
```

`--existing-only` 仅处理已登记项目，跳过新题和扩展准入，原调度器空闲即退出。启用滚动补位时会拒绝启动。无私有续研清单的新引擎可独立工作。已有续研记录但缺少对应清单时会阻断。用环境变量 `AR_PAPER_PRIORITY` 指定以逗号分隔的项目 ID，可调整分流复核顺序。

若后续明确启用在线科研，再看 [后台运行规程](autoresearch/SESSION_CYCLE.md)。在线审核需要单独的科研 CLI 配置目录 `~/.codex-research`。使用原始会话队列时，所有席位合计上限 20。通用工作及二审使用 gpt-6.3-astra，首审使用 gpt-6.2-astra。保持独立临时线程及双审门槛。没有模型权限时保留阻断。
