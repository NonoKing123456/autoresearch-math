"""Render a timestamped, read-only view of a research session."""
from datetime import datetime
from pathlib import Path
import json
import tempfile
from zoneinfo import ZoneInfo

if __package__:
    from . import literature_review
else:
    import literature_review

NAMES = {}
ROLES = {"paper_review":"独立成篇复核","redteam2":"异构二审","policy_review":"期刊政策核验", "l4_overlap":"L4 重合复核", "speed_validation":"速测正式验证", "l4_topic":"L4 专项筛查", "l4_upgrade":"L4 晋级评估", "prove":"攻坚证明", "speedtest":"限时速测", "literature":"文献核读", "priority":"首创性复核",
         "custom":"独立挑错", "weigh":"贡献评估", "verify":"独立验算", "redteam":"冷读红队",
         "scope":"范围审查", "draft":"写作", "director":"例外处置", "calibrate":"期刊校准"}
STAGES = {"SCOUT":"G0 初筛", "GATE1_MVP":"G1 证明", "GATE2_VERIFY":"G2 验证", "GATE3_CALIBRATE":"G3 校准",
          "GATE4_DRAFT":"G4 成稿", "PARKED_BLOCKED":"停放", "READY_FOR_AUTHOR":"待作者确认", "RESERVE":"候补"}


ROLES.update(scout_high="高难选题检索", triage="独立分诊", policy_review="期刊政策核验")


def render(state, reg, portfolio):
    root = Path(state["engine"]) / "autoresearch/runs"
    occ = state["occupancy"]
    stamp = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y-%m-%d %H:%M:%S")
    rows = ["# 数学科研项目进度", "", f"北京时间 {stamp} 的队列快照。"
            f"调度器{'运行中' if state['scheduler'] else '未运行'}。", "",
            f"在研 **{occ['wip']}/{occ['wip_limit']}** 项，"
            f"共 **{occ['claimed_agents']}** 个执行席持单，"
            f"其中涉及 **{occ['claimed_registry_projects']}** 个已登记项目。"
            "停放稿可单独复核，选题侦察和分诊尚不计入在研数。", "",
            "| 研究方向 | 项目阶段 | 当前工单 | 已有证据 |", "|---|---|---|---|"]
    cli = occ.get("cli", {})
    if cli.get("enabled") or cli.get("running") or cli.get("blocked"):
        status = ("暂停" if cli["paused"] else "阻断" if cli["blocked"] else
                  "进程持锁" if cli["running"] else "未运行")
        rows[-2:-2] = [f"后台 Codex CLI {status}，持单 **{cli['claimed']}** 张，"
                       f"累计交付 **{cli['delivered']}** 张。双审使用独立专席，交付数不代表过关数。", ""]
    if occ.get("claimed_roles"):
        roles = "、".join(f"{ROLES.get(k,k)} {n} 席" for k,n in
                          sorted(occ["claimed_roles"].items(), key=lambda item: -item[1]))
        rows[-2:-2] = [f"当前持单分工为{roles}。", ""]
    if occ.get("policy_wait"):
        rows[-2:-2] = [f"另有 **{len(occ['policy_wait'])}** 项等待期刊 AI 政策复核，"
                       "不占在研名额。按 UTC 换日（北京时间 08:00）及可用名额返回 G3。", ""]
    if occ.get("rolling_refill", {}).get("enabled"):
        feed = "已连接" if occ["rolling_refill"]["running"] else "未连接"
        rows[-2:-2] = [f"滚动选题{feed}。执行席上限 **{occ['registered_job_cap']}**，"
                       f"当前待领取普通工单 **{occ['ordinary_pending']}** 张。", ""]
    waiting = occ.get("review_wait", {})
    if waiting:
        rows[-2:-2] = [f"另有 **{len(waiting)}** 项等待冷审，不占在研名额。", ""]
    reasons = {}
    history = root.parent / "history.jsonl"
    if history.is_file():
        with history.open(encoding="utf-8") as events:
            for line in events:
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if event.get("changes", {}).get("stage", {}).get("new") == "PARKED_BLOCKED":
                    reasons[event["project"]] = event.get("reason") or ""
    if models := occ.get("review_models"):
        rows[-2:-2] = [f"指定模型为通用席 {occ['ordinary_model']}，首审 {models['redteam']}，"
                       f"二审 {models['redteam2']}。实际交付以工单回执为准。", ""]
    for role, model in occ.get("unavailable_reviews", {}).items():
        rows[-2:-2] = [f"**{ROLES[role]}受阻**。指定模型 {model} 当前不可用。依赖该审查的项目保留在 G2。", ""]
    tracks = occ.get("tracks", {})
    if tracks.get("targets"):
        used = tracks.get("occupied", {})
        text = "、".join(f"{k} {used.get(k,0)}/{v}" for k,v in tracks["targets"].items())
        rows[-2:-2] = [f"调度中任务与目标席位为 {text}，另有 {used.get('support',0)} 个辅助任务。"
                       "空位可借用，轨道表示投入方向，论文等级仍待审定。",""]
    for p in reg["projects"]:
        key = p["id"]
        d = root / key
        label = NAMES.get(key,p.get("title_short",key)).replace("|","/").replace("\n"," ")
        old = portfolio.get(key)
        if old:
            pdf = next((Path(state["engine"]).parent / "shared" / "papers" / old["paper"]).glob("*.pdf"),None)
            if pdf:
                label += f" · [旧稿]({pdf})"
        stage = STAGES.get(p["stage"],p["stage"])
        if p["stage"] == "READY_FOR_AUTHOR" and not state["reviews"].get(key, {}).get("ready_current"):
            stage = "签收证据待复核"
        if key in occ.get("policy_wait", {}):
            stage = "G3 等待期刊政策复核"
        elif key in waiting:
            wait = waiting[key]
            reason = "等待模型恢复" if wait["role"] in occ.get("unavailable_reviews", {}) else "等待调度空位"
            stage += f" · {reason} {wait['model']}"
        elif level := tracks.get("projects", {}).get(key):
            stage += " · 调度轨 " + level
        jobs = [ROLES.get(t["role"],t["role"]) if t["stage"]=="claimed" else
                ("待领取" if t["stage"]=="pending" else "交回待收")
                for t in state["active"] if t["project"] in (key,"director-"+key)]
        evidence = []
        reason = reasons.get(key, "") if p["stage"] == "PARKED_BLOCKED" else ""
        if reason.startswith("L4 "):
            evidence.append(reason.replace("|","/").replace("\n"," ")[:145])
        if p.get("g2_repairs"):
            evidence.append(f"G2 返修 {p['g2_repairs']}/2")
        if p.get("paper_parent"):
            evidence.append(f"独立题，源自 {p['paper_parent']}")
        if p.get("paper_decisions"):
            decision = p["paper_decisions"][-1]
            f = d / "paper_candidates" / decision["snapshot"] / "decision.json"
            evidence.append(f"[独立成篇 {decision['verdict']}]({f})")
            if decision.get("admission_error"):
                evidence.append("立题证据需复核")
        if p.get("paper_child"):
            evidence.append("已另立 " + p["paper_child"])
        if p.get("progress_reviews"):
            evidence.append(f"连续未获进展 {p.get('g1_stall',0)} 轮")
        reread = any((d / name).exists() for name in ("literature_recall.json","literature_evidence.md","history/literature"))
        current = literature_review.status(d,p) if reread else None
        for verdict in ("PRIOR_FOUND", "WAIT"):
            if "literature " + verdict in reason:
                current = verdict
        if current == "PENDING":
            evidence.append("文献待重核")
        elif current == "RELEVANT":
            evidence.append("文献已重核")
        for name, field, title in (("literature_review","verdict","查新"),("speedtest_report","status","速测"),
                                   ("prove_report","status","证明"),("weight_check","verdict","评估")):
            if current in {"PENDING", "PRIOR_FOUND", "WAIT"} and reason.startswith("L4 ") and name == "literature_review":
                continue
            if current == "PENDING" and name == "literature_review":
                continue
            if current in {"PENDING", "WAIT", "PRIOR_FOUND"} and name != "literature_review":
                title = "旧" + title
            f = d/(name+".json")
            if f.is_file():
                try:
                    report = json.loads(f.read_bytes())
                    result = report.get(field)
                    if name == "weight_check" and report.get("projected_level_as_is"):
                        result = f"{result} · 预估 {report['projected_level_as_is']}"
                    if result:
                        evidence.append(f"[{title} {result}]({f})")
                except (OSError,ValueError,AttributeError):
                    evidence.append(f"{title}待核")
        for field, name, title in (("proof","speed_review","独立挑错"),("priority","priority_review","首创性"),
                                   ("validation","speed_validation","速测正式验证")):
            verdict = state["reviews"].get(key,{}).get(field)
            if field == "validation" and verdict == "PENDING":
                evidence.append("速测待验证")
            if verdict and verdict not in ("SKIP","PENDING"):
                f = d / (name+".json")
                evidence.append(f"[{title} {verdict}]({f})" if f.exists() else f"{title} {verdict}")
        rows.append(f"| {label} | {stage} | {', '.join(jobs) or '—'} | {' · '.join(evidence) or '—'} |")
    rows += ["", "PROVED 是执行者的报告，SUPPORTED 是一次独立检查的意见。"
             "READY_FOR_VALIDATION 表示值得进一步验证，INCONCLUSIVE 表示证据不足。"
             "ADMIT 只准另立题，新题从 G0 开始。VALIDATED 仅指速测复核，是否过关以项目阶段为准。旧稿的内部签收和续研分别记录。"]
    return "\n".join(rows)+"\n"


def save(path, state, reg, portfolio):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as f:
        f.write(render(state,reg,portfolio))
    Path(f.name).replace(path)
