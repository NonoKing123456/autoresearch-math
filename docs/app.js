(() => {
  const DATA = window.AUTORESEARCH_DATA;
  if (!DATA) return;

  let lang = "en";
  let activeGate = 0;
  let activeTier = "ALL";
  let activeBucket = "ALL";
  let activeSort = "tier";
  let searchQuery = "";
  let openPaperId = null;
  let activePreset = "frontier";

  const OV = DATA.overview;
  const UE = DATA.unit_economics;

  const I18N = {
    en: {
      nav_arch: "Architecture",
      nav_econ: "Throughput & Cost",
      nav_tiers: "Tier Ladder",
      nav_corpus: "Zenodo Corpus",
      nav_code: "Codebase",
      nav_inv: "Invariants",
      hero_eyebrow: "MONOGRAPH & SYSTEM REPORT · NOVEMBER 2026",
      hero_title: "Evidence-Gated Autonomous Mathematical Research",
      hero_lead:
        "AutoResearch 2.0 is a deterministic five-gate orchestration system that takes open mathematical problems from literature triage to independently verified proofs, benchmark-calibrated manuscripts, and archived Zenodo preprints.",
      hero_thesis:
        "Before a single line of LaTeX is written, independent code re-implements every finite check from raw definitions, two isolated reasoning models try to refute the proof, and at least five recent published papers from target journals calibrate its weight.",
      hero_cta_corpus: `Browse ${OV.zenodo_published} Zenodo Preprints`,
      hero_cta_cost: "Inspect Per-Paper Cost",
      hero_disclosure:
        "Open AI-Driven Research & Anti-Collision Feed: all 49 preprints are openly AI-assisted (AutoResearch 2.0), independently code-verified, dual-model red-teamed, human-reviewed, and published as static HTML + JSON feeds so other AI pipelines detect solved problems at triage.",
      ledger_title: "EMPIRICAL LEDGER",
      arch_title: "Five-Gate Pipeline & Dual-Track Architecture",
      arch_sub:
        "A Director orchestrates isolated reasoning workers (primary solver plus a distinct secondary model for cold cross-examination) across five strict state-machine gates. Standard Track targets solid specialist venues (L1–L2); High Track adds multi-round proving, weight checks, dual-model cold red-teaming, and pre/post-draft mock refereeing for L3+ flagships.",
      funnel_title: "Portfolio Conversion Funnel",
      funnel_unit: `projects · share of ${OV.total_projects}`,
      econ_title: "Throughput, Cache Mechanics & Per-Paper Cost",
      econ_sub:
        `Measured directly across ${OV.total_worker_runs.toLocaleString("en-US")} logged worker runs (${OV.total_worker_hours} worker-hours, ${OV.success_rate_pct}% ok) running up to ${OV.max_parallel_workers} concurrent jobs. Prefix caching averaged ${OV.cache_hit_pct}% across ${(OV.total_input_tokens / 1e9).toFixed(2)}B input tokens.`,
      daily_title: "Daily Worker Throughput",
      daily_unit: "runs / day",
      role_title: "Compute Time by Worker Role",
      role_unit: "mean min · total hrs",
      calc_title: "Per-Paper Unit Economics (Observed Tokens)",
      calc_sub:
        `Medians and means across all ${OV.zenodo_published} published Zenodo papers (${UE.standard.count} Standard Track, ${UE.high.count} High Track). Select a preset or enter custom $/1M rates to compute equivalent API spend.`,
      rate_uncached: "Uncached ($/1M)",
      rate_cached: "Cached ($/1M)",
      rate_output: "Output ($/1M)",
      role_table_title: "Per-Role Execution Telemetry",
      tiers_title: "Journal Tier Ladder (L0–L5) & Academic Benchmarks",
      tiers_sub:
        "Every manuscript is calibrated against a frozen ladder of 100+ peer-reviewed mathematics journals across 12 fields, anchored to Gate-3 paper-to-paper Crossref benchmarks rather than raw 2-year Impact Factor.",
      tiers_note:
        "Why raw Impact Factor misleads in mathematics: L3 flagships such as Transactions of the AMS (OpenAlex 2yr-citedness 2.49, h=296) and JCTA (2.34) have lower short-window citation counts than broader L1 applied journals such as JCAM (2.95) or Applied Mathematics Letters (2.86).",
      corpus_title: "Published Zenodo Preprint Corpus",
      corpus_sub:
        `All ${OV.zenodo_published} preprints archived on Zenodo with permanent DOIs (ORCID 0009-0002-0607-1355): ${OV.l3_zenodo} L3, ${OV.l2_zenodo} L2, and ${OV.l1_zenodo} L1, including ${OV.submitted_journals} submitted to ${OV.submitted_journals} distinct journals. Select any entry for its abstract, citation, and exact compute bill.`,
      code_title: "Model-Agnostic Codebase",
      code_sub:
        "The full orchestrator, state machine, JSON schemas, role prompts, LaTeX linter, and Zenodo publisher are open-sourced under MIT with zero hardcoded vendor SDKs or model endpoints. Plug any reasoning backend via AUTORESEARCH_WORKER_CMD.",
      inv_title: "Hard Engineering Invariants",
      inv_sub:
        "Six structural rules enforced in code by ar.py to prevent premature formatting, venue inflation, and unverified claims.",
      back_top: "Top",
    },
    zh: {
      nav_arch: "流水线架构",
      nav_econ: "效率与成本",
      nav_tiers: "L等级标准",
      nav_corpus: "Zenodo 论文",
      nav_code: "开源代码",
      nav_inv: "工程不变量",
      hero_eyebrow: "系统工程报告与预印本目录 · 2026年11月",
      hero_title: "证据门控的自主数学研究流水线",
      hero_lead:
        "AutoResearch 2.0 是一套确定性的五关状态机编排系统，将公开数学问题从文献查重推进至独立代码验算、双模型冷红队审查、真实期刊基准校准、LaTeX 成稿与 Zenodo 预印本归档。",
      hero_thesis:
        "在动笔写第一行 LaTeX 之前，独立程序必须从原始定义重写全部有限验算，两个隔离模型轮番试图推翻证明，并拉取目标期刊至少五篇近期真论文校准分量——每一关只认落盘证据，不信模型自评。",
      hero_cta_corpus: `浏览 ${OV.zenodo_published} 篇 Zenodo 预印本`,
      hero_cta_cost: "查看单篇成本测算",
      hero_disclosure:
        "明牌 AI 科研与防撞题接口：本库 49 篇预印本均明牌由 AutoResearch 2.0 自主数学研究流水线产出，经独立代码验算、双模型冷红队与人类作者审阅，并提供静态论文页、llms.txt 与 JSON 机器接口，供其他 AI 科研流水线选题阶段直接抓取防撞题。",
      ledger_title: "实测总账",
      arch_title: "五关状态机与双轨（标准档 / 冲击档）构造",
      arch_sub:
        "总控（Director）通过 ar.py 与 autopilot.py 调度隔离的推理工作节点（主推节点 + 异构第二模型交叉核验）。标准档面向扎实专刊（L1–L2）；冲击档叠加多轮攻坚证明、分量评估、双模型冷红队及稿前/稿后双模拟严审，直指 L3+ 顶刊。",
      funnel_title: "全组合转化漏斗",
      funnel_unit: `立项数 · 占 ${OV.total_projects} 篇比例`,
      econ_title: "产出效率、前缀缓存机制与单篇成本",
      econ_sub:
        `汇总自 ${OV.total_worker_runs.toLocaleString("en-US")} 次真实落盘 Worker 调用（${OV.total_worker_hours} 核时，成功率 ${OV.success_rate_pct}%，最高 ${OV.max_parallel_workers} 路并发）。在 ${(OV.total_input_tokens / 1e9).toFixed(2)}B 输入 Token 中，前缀缓存命中率达 ${OV.cache_hit_pct}%。`,
      daily_title: "每日 Worker 吞吐量",
      daily_unit: "次调用 / 天",
      role_title: "各角色平均耗时与总时长",
      role_unit: "均耗时(分) · 总核时",
      calc_title: "单篇论文实测 Token 与等价 API 成本",
      calc_sub:
        `按全部 ${OV.zenodo_published} 篇已发布 Zenodo 论文实测账单统计（标准档 ${UE.standard.count} 篇，冲击档 ${UE.high.count} 篇）。可一键切换预设费率或自定义每百万 Token 单价。`,
      rate_uncached: "未命中 ($/1M)",
      rate_cached: "缓存 ($/1M)",
      rate_output: "输出 ($/1M)",
      role_table_title: "分角色执行明细",
      tiers_title: "L0–L5 期刊分级标准与主流学术指标对照",
      tiers_sub:
        "全部成果对照定级前即冻结的 100+ 本正规数学期刊阶梯（覆盖 12 个学科方向），以 Gate 3 对照目标期刊 >=5 篇近期真论文的结果定档，不单看 2 年影响因子。",
      tiers_note:
        "为何数学领域不能只看影响因子（IF）：纯数学引用周期长达 10–30 年，公认 L3 旗舰如 Trans. AMS（OpenAlex 2年均引 2.49，h=296）与 JCTA（2.34）的短期均引低于 L1 应用刊如 JCAM（2.95）或 AML（2.86）。",
      corpus_title: "已发布 Zenodo 预印本全集",
      corpus_sub:
        `全部 ${OV.zenodo_published} 篇预印本均已在 Zenodo 发布并绑定 ORCID 0009-0002-0607-1355（${OV.l3_zenodo} L3 · ${OV.l2_zenodo} L2 · ${OV.l1_zenodo} L1），含 ${OV.submitted_journals} 篇已投至 ${OV.submitted_journals} 本独立期刊。点击任意条目可展开摘要、一键复制引用及该篇实测算力账单。`,
      code_title: "模型无关的开源项目架构",
      code_sub:
        "完整五关编排器、多路自动调度器、11 套 JSON Schema、11 套角色提示词、LaTeX 质检与 Zenodo 发布脚本均以 MIT 协议开源，零绑定具体 AI 厂商接口；通过 AUTORESEARCH_WORKER_CMD 即可接入任意推理后端。",
      inv_title: "六条工程硬不变量",
      inv_sub:
        "由编排器 ar.py 在代码层强制执行，彻底杜绝提前套模板、虚高定级与未经独立验证的结论。",
      back_top: "返回顶部",
    },
  };

  const GATES = [
    {
      code: "G0",
      roleKeys: ["scout_high", "speedtest"],
      en: {
        name: "Triage & Precedent",
        short: "Triage",
        roles: "scout_high · precedent_gate · speedtest",
        summary: "Screens open problems from published papers, monographs, or surveys against Crossref, arXiv, and public AI-solved catalogs before spending proving budget.",
        evidence: [
          "precedent_report.json confirms no existing proof or short classical reduction.",
          "Published provenance recorded; puzzle pools and benchmark dumps excluded.",
          "High Track runs a 1-hour speedtest to confirm non-trivial depth before multi-round proving.",
        ],
        high: "1-hour quick-solve test; central L3+ source required; field-bucket breadth cap (<=40% combinatorics).",
      },
      zh: {
        name: "选题查重与速测",
        short: "选题查重",
        roles: "scout_high · precedent_gate · speedtest",
        summary: "在投入证明算力前，先检索 Crossref、arXiv 与公开 AI 求解目录，确认问题有已发表出处且未被覆盖。",
        evidence: [
          "precedent_report.json 核验无已有定理覆盖或平凡归约。",
          "仅采纳已发表期刊、专著或综述中的明确公开问题，排除刷题库。",
          "冲击档执行 1 小时 speedtest，确认问题具备 L3+ 深度。",
        ],
        high: "叠加 1 小时速测；要求 L3+ 期刊来源；领域分布受广度约束（组合占比 <=40%）。",
      },
    },
    {
      code: "G1",
      roleKeys: ["prove", "weigh"],
      en: {
        name: "Minimal Viable Proof",
        short: "Proof",
        roles: "prove · weigh",
        summary: "Derives a complete, self-contained proof in plain Markdown (PROOF_NOTE.md) with explicit lemmas and computational certificates. No LaTeX journal shell is allowed yet.",
        evidence: [
          "PROOF_NOTE.md states exact hypotheses, theorems, and complete proof steps.",
          "Standard Track kill rule: 2 consecutive failed bridges without a new idea -> PARKED_BLOCKED.",
          "High Track runs iterative prove + weigh cycles (up to 8 rounds) until weight_check.json returns L3_READY or banks a verified L2 result.",
        ],
        high: "Multi-round proving with persistent RESEARCH_LOG.md, optional parallel routes (--route A/B/C), and weigher calibration.",
      },
      zh: {
        name: "最小可行证明",
        short: "推导证明",
        roles: "prove · weigh",
        summary: "在纯 Markdown（PROOF_NOTE.md）中完成完整自洽证明与精确计算证书，严禁在此阶段套用期刊 LaTeX 模板。",
        evidence: [
          "PROOF_NOTE.md 给出精确定义、定理陈述、完整证明与显式依赖。",
          "标准档熔断规则：核心桥连续 2 轮无新思路即自动标记 PARKED_BLOCKED。",
          "冲击档循环执行 prove + weigh（最多 8 轮），直至分量评估返回 L3_READY 或按保底级别落袋。",
        ],
        high: "持久化 RESEARCH_LOG.md、多路线并行探索（--route A/B/C）以及逐轮分量评估 weigh。",
      },
    },
    {
      code: "G2",
      roleKeys: ["verify", "redteam", "redteam2"],
      en: {
        name: "Dual Verify & Red-Team",
        short: "Verify",
        roles: "verify · redteam · redteam2",
        summary: "Separates mathematical truth from drafting. Independent code re-implements every finite/exact check from definitions while cold adversarial red-teams try to kill the theorem.",
        evidence: [
          "Track A (verify): fresh exact-rational / interval / exhaustive implementation — forbidden to read author scripts.",
          "Track B (redteam): isolated cold session with zero optimistic framing; must return PASS with 0 FATAL/MAJOR flaws.",
          "High Track requires a second independent cold red-team (redteam2) on a distinct secondary reasoning model.",
        ],
        high: "Dual-model cold adversarial audit both PASS and timestamped newer than PROOF_NOTE.md.",
      },
      zh: {
        name: "双轨验证与冷红队",
        short: "验算红队",
        roles: "verify · redteam · redteam2",
        summary: "将数学正确性彻底隔离于论文写作之前：独立代码从原始定义重写验算，冷红队以“枪毙论文”为唯一目标审查漏洞。",
        evidence: [
          "A 轨（verify）：禁止读取作者脚本，用精确有理数/区间算术或穷举独立重写验算程序。",
          "B 轨（redteam）：完全屏蔽乐观上下文，仅凭证明与文献查错，必须返回 PASS 且 0 致命/重大缺陷。",
          "冲击档强制引入异构第二模型执行第二轮完全独立的冷红队（redteam2）。",
        ],
        high: "双模型独立冷红队双 PASS，且时间戳晚于最新证明。",
      },
    },
    {
      code: "G3",
      roleKeys: ["calibrate", "referee"],
      en: {
        name: "Venue Calibration",
        short: "Calibrate",
        roles: "venue_benchmark · calibrate · referee",
        summary: "Eliminates venue inflation by fetching >=5 real 2024–2026 published papers per candidate journal from Crossref across >=2 publishers and scoring desk-reject risk honestly.",
        evidence: [
          "At least 2 candidate journals from >=2 publishers, each anchored to >=5 Crossref benchmark papers.",
          "Frozen L0–L5 journal ladder (VENUE_TIERS.md); per-journal cap of <=2 in-flight manuscripts.",
          "High Track runs a full journal-specific mock referee report (referee_report.json); REJECT blocks Gate 3.",
        ],
        high: "Full mock referee report against target L3+ journal standards; all major_concerns carried into Gate 4.",
      },
      zh: {
        name: "期刊基准定级",
        short: "基准定级",
        roles: "venue_benchmark · calibrate · referee",
        summary: "杜绝盲目抬高期刊档次：从 Crossref 拉取至少 2 家出版商、每刊 >=5 篇近期真论文逐一比对分量与拒稿风险。",
        evidence: [
          "至少 2 本不同出版商候选期刊，每本绑定 >=5 篇近期真实发表基准论文。",
          "遵循冻结的 L0–L5 期刊阶梯，且同主投期刊在研稿件上限 <=2 篇。",
          "冲击档执行完整模拟审稿（referee_report.json），REJECT 直接拦截，修改清单传入 Gate 4。",
        ],
        high: "按目标 L3+ 期刊标准出具完整模拟审稿意见，所有重大问题与修改项强制传入写稿关。",
      },
    },
    {
      code: "G4",
      roleKeys: ["draft", "referee_draft"],
      en: {
        name: "Draft, Referee & Bundle",
        short: "Publish",
        roles: "draft · referee_draft · bundle · export_zenodo",
        summary: "Compiles clean journal LaTeX with verified DOIs, enforces a post-draft referee re-check whenever Gate 3 raised major concerns, and builds clean upload + Zenodo preprint bundles.",
        evidence: [
          "LaTeX builds cleanly with ok=true, 0 overfull hboxes, 0 undefined refs/citations, and clean prose lint.",
          "Post-draft referee (referee_draft) inspects finished main.tex + refs.bib and requires 0 remaining major concerns.",
          "Produces AUTHOR_REVIEW_GUIDE.md (20-min human audit guide), clean journal upload.zip, and neutral Zenodo PDF.",
        ],
        high: "Closed-loop draft -> referee_draft verification until major_concerns == 0 before bundling.",
      },
      zh: {
        name: "成稿复审与打包",
        short: "成稿发布",
        roles: "draft · referee_draft · bundle · export_zenodo",
        summary: "编译零报错 LaTeX、逐条核实引文 DOI，并对有重大严审意见的高档稿件执行稿后复审，最终输出干净投稿包与预印本。",
        evidence: [
          "本地编译满足 ok=true、0 overfull、0 未定义引用，并通过去内部术语与去自毁措辞检查。",
          "稿后严审（referee_draft）直接审查正式 main.tex 与 refs.bib，必须将 major_concerns 清零方可通过。",
          "同步输出 20 分钟作者审阅指南 AUTHOR_REVIEW_GUIDE.md、干净投稿 upload.zip 与中性 Zenodo 预印本。",
        ],
        high: "形成 draft -> referee_draft 闭环复检，重大意见未清零前拒绝打包放行。",
      },
    },
  ];

  const fmtInt = (n) => Number(n || 0).toLocaleString("en-US");
  const fmtTok = (n) => {
    if (n >= 1e9) return (n / 1e9).toFixed(2) + "B";
    if (n >= 1e6) return (n / 1e6).toFixed(2) + "M";
    if (n >= 1e3) return (n / 1e3).toFixed(0) + "K";
    return String(n);
  };
  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  function renderHeroLedger() {
    const o = DATA.overview;
    document.getElementById("ledger-span").textContent = `${o.calendar_start} — ${o.calendar_end.slice(5)}`;
    const cells =
      lang === "en"
        ? [
            { label: "Zenodo Preprints", val: o.zenodo_published, sub: `${o.l3_zenodo} L3 · ${o.l2_zenodo} L2 · ${o.l1_zenodo} L1`, accent: true },
            { label: "Journal Submissions", val: o.submitted_journals, sub: "11 distinct journals (0 collision)" },
            { label: "Completed Drafts", val: o.completed_manuscripts, sub: `out of ${o.total_projects} tracked` },
            { label: "Audited Worker Runs", val: fmtInt(o.total_worker_runs), sub: `${o.success_rate_pct}% ok · ${o.total_worker_hours}h` },
            { label: "Prompt Cache Hit", val: `${o.cache_hit_pct}%`, sub: `${fmtTok(o.cached_input_tokens)} / ${fmtTok(o.total_input_tokens)}` },
            { label: "Parallel Concurrency", val: `${o.max_parallel_workers}×`, sub: `WIP cap ${o.wip_limit} · ${o.calendar_days} active days` },
          ]
        : [
            { label: "Zenodo 公开预印本", val: o.zenodo_published, sub: `${o.l3_zenodo} L3 · ${o.l2_zenodo} L2 · ${o.l1_zenodo} L1`, accent: true },
            { label: "已投学术期刊", val: o.submitted_journals, sub: "11 本独立期刊（0 撞车）" },
            { label: "已完成全套成稿", val: o.completed_manuscripts, sub: `总立项 ${o.total_projects} 篇` },
            { label: "实测 Worker 调用", val: fmtInt(o.total_worker_runs), sub: `成功率 ${o.success_rate_pct}% · ${o.total_worker_hours} 核时` },
            { label: "前缀缓存命中率", val: `${o.cache_hit_pct}%`, sub: `${fmtTok(o.cached_input_tokens)} / ${fmtTok(o.total_input_tokens)}` },
            { label: "最高并发度", val: `${o.max_parallel_workers}×`, sub: `在研上限 ${o.wip_limit} · ${o.calendar_days} 个活跃日` },
          ];
    document.getElementById("hero-metrics").innerHTML = cells
      .map(
        (c) => `
      <div class="ledger-cell">
        <dt>${esc(c.label)}</dt>
        <dd class="${c.accent ? "accent" : ""}">${esc(c.val)}</dd>
        <span class="sub-note">${esc(c.sub)}</span>
      </div>`
      )
      .join("");
  }

  function renderGates() {
    const strip = document.getElementById("gate-strip");
    strip.innerHTML = GATES.map((g, idx) => {
      const t = g[lang];
      return `
        <button type="button" class="gate-tab ${idx === activeGate ? "active" : ""}" data-gate="${idx}" role="tab" aria-selected="${idx === activeGate}">
          <span class="g-code">${g.code}</span>
          <span class="g-name">${esc(t.name)}</span>
          <span class="g-short">${esc(t.short)}</span>
          <span class="g-role">${esc(t.roles)}</span>
        </button>`;
    }).join("");
    strip.querySelectorAll(".gate-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeGate = Number(btn.dataset.gate);
        renderGates();
      });
    });

    const g = GATES[activeGate];
    const t = g[lang];
    const matched = DATA.role_stats.filter((r) => g.roleKeys.includes(r.role));
    const totalRuns = matched.reduce((s, r) => s + r.runs, 0);
    const totalHrs = matched.reduce((s, r) => s + r.total_hours, 0);
    const weightedOk = totalRuns ? matched.reduce((s, r) => s + r.ok_rate * r.runs, 0) / totalRuns : 100;

    document.getElementById("gate-detail").innerHTML = `
      <div>
        <h4>${g.code} · ${esc(t.name)}</h4>
        <p>${esc(t.summary)}</p>
        <h4>${lang === "en" ? "Machine-Checkable Evidence Contract" : "落盘证据放行条件"}</h4>
        <ul>${t.evidence.map((e) => `<li>${esc(e)}</li>`).join("")}</ul>
      </div>
      <div class="gate-meta-col">
        <h4>${lang === "en" ? "Worker Roles Invoked" : "调用角色"}</h4>
        <p class="mono" style="font-size:0.82rem;color:var(--ink);margin-bottom:0">${esc(t.roles)}</p>
        <div class="gate-telemetry">
          <div><span>${lang === "en" ? "Logged Runs" : "实测调用"}</span><strong>${fmtInt(totalRuns)}</strong></div>
          <div><span>${lang === "en" ? "Compute" : "累计核时"}</span><strong>${totalHrs.toFixed(1)}h</strong></div>
          <div><span>${lang === "en" ? "Success" : "成功率"}</span><strong>${weightedOk.toFixed(1)}%</strong></div>
        </div>
        <div class="track-split">
          <h4>${lang === "en" ? "High Track (L3+) Addition" : "冲击档（L3+）加强机制"}</h4>
          <p style="margin-bottom:0">${esc(t.high)}</p>
        </div>
      </div>`;
  }

  function renderFunnel() {
    const items = DATA.funnel;
    const maxVal = items[0].count || 1;
    const stageZh = {
      "G0 Registered": "G0 立项查重",
      "G1 Proved": "G1 完成证明",
      "G2 Verified & Red-Teamed": "G2 独立验算与冷红队",
      "G3 Venue Calibrated": "G3 真实文献基准定级",
      "G4 Drafted & Bundled": "G4 LaTeX 成稿打包",
      "Zenodo Published (DOI)": "Zenodo 公开归档（DOI）",
      "Journal Submitted": "已投学术期刊",
    };
    document.getElementById("funnel-chart").innerHTML =
      `<div class="bar-ledger">` +
      items
        .map((it, i) => {
          const pct = Math.round((100 * it.count) / maxVal);
          const cls = i >= 5 ? "accent" : i >= 2 ? "slate" : "";
          const label = lang === "zh" ? stageZh[it.stage] || it.stage : it.stage;
          return `
            <div class="bar-row">
              <span class="bar-label">${esc(label)}</span>
              <div class="bar-track"><div class="bar-fill ${cls}" style="width:${pct}%"></div></div>
              <span class="bar-val">${it.count} (${pct}%)</span>
            </div>`;
        })
        .join("") +
      `</div>`;
  }

  window.__AR_PART1 = {
    I18N, fmtInt, fmtTok, esc, renderHeroLedger, renderGates, renderFunnel,
    getState: () => ({ lang, activeGate, activeTier, activeBucket, activeSort, searchQuery, openPaperId, activePreset }),
    setState: (patch) => {
      if ("lang" in patch) lang = patch.lang;
      if ("activeTier" in patch) activeTier = patch.activeTier;
      if ("activeBucket" in patch) activeBucket = patch.activeBucket;
      if ("activeSort" in patch) activeSort = patch.activeSort;
      if ("searchQuery" in patch) searchQuery = patch.searchQuery;
      if ("openPaperId" in patch) openPaperId = patch.openPaperId;
      if ("activePreset" in patch) activePreset = patch.activePreset;
    },
  };
})();

(() => {
  const DATA = window.AUTORESEARCH_DATA;
  const P1 = window.__AR_PART1;
  if (!DATA || !P1) return;
  const { fmtInt, fmtTok, esc, getState, setState } = P1;

  const PRICING_PRESETS = [
    { id: "frontier", en: "Frontier ($2.50 / $0.25 / $15)", zh: "前沿基准 ($2.50 / $0.25 / $15)", u: 2.5, c: 0.25, o: 15.0 },
    { id: "high", en: "High-Reasoning ($5 / $0.50 / $25)", zh: "高推档 ($5 / $0.50 / $25)", u: 5.0, c: 0.5, o: 25.0 },
    { id: "economy", en: "Economy ($1 / $0.10 / $6)", zh: "轻量档 ($1 / $0.10 / $6)", u: 1.0, c: 0.1, o: 6.0 },
  ];

  function calcUsd(uncached, cached, out, useCache = true) {
    const rU = parseFloat(document.getElementById("rate-uncached").value) || 0;
    const rC = parseFloat(document.getElementById("rate-cached").value) || 0;
    const rO = parseFloat(document.getElementById("rate-output").value) || 0;
    const inCost = useCache ? (uncached * rU + cached * rC) / 1e6 : ((uncached + cached) * rU) / 1e6;
    return inCost + (out * rO) / 1e6;
  }

  function renderPresets(onChange) {
    const { lang, activePreset } = getState();
    const wrap = document.getElementById("rate-presets");
    wrap.innerHTML = PRICING_PRESETS.map(
      (p) => `<button type="button" class="preset-btn ${p.id === activePreset ? "active" : ""}" data-preset="${p.id}">${esc(p[lang])}</button>`
    ).join("");
    wrap.querySelectorAll(".preset-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const p = PRICING_PRESETS.find((x) => x.id === btn.dataset.preset);
        if (!p) return;
        document.getElementById("rate-uncached").value = p.u.toFixed(2);
        document.getElementById("rate-cached").value = p.c.toFixed(2);
        document.getElementById("rate-output").value = p.o.toFixed(2);
        setState({ activePreset: p.id });
        renderPresets(onChange);
        onChange();
      });
    });
  }

  function renderCacheSavings() {
    const { lang } = getState();
    const o = DATA.overview;
    const withCache = calcUsd(o.uncached_input_tokens, o.cached_input_tokens, o.output_tokens, true);
    const noCache = calcUsd(o.uncached_input_tokens, o.cached_input_tokens, o.output_tokens, false);
    const saved = Math.max(0, noCache - withCache);
    const pct = noCache > 0 ? (100 * saved) / noCache : 0;
    document.getElementById("cache-savings-line").innerHTML =
      lang === "en"
        ? `Portfolio total across ${fmtInt(o.total_worker_runs)} runs: <strong>$${withCache.toFixed(0)}</strong> with ${o.cache_hit_pct}% prefix cache vs. $${noCache.toFixed(0)} uncached — saving <strong>$${saved.toFixed(0)} (${pct.toFixed(1)}%)</strong>.`
        : `全库 ${fmtInt(o.total_worker_runs)} 次调用总账：含 ${o.cache_hit_pct}% 前缀缓存等价 <strong>$${withCache.toFixed(0)}</strong>，无缓存需 $${noCache.toFixed(0)} — 缓存节省 <strong>$${saved.toFixed(0)}（${pct.toFixed(1)}%）</strong>。`;
  }

  function renderDailyChart() {
    const rows = DATA.daily_runs;
    const maxV = Math.max(...rows.map((r) => r.runs), 1);
    const w = 420, h = 188, padB = 30, padT = 22, padL = 12, padR = 12;
    const plotH = h - padB - padT;
    const step = (w - padL - padR) / rows.length;
    const barW = Math.min(46, step * 0.56);

    const bars = rows
      .map((r, i) => {
        const cx = padL + step * i + step / 2;
        const bh = Math.max(3, (r.runs / maxV) * plotH);
        const y = padT + plotH - bh;
        const isPeak = r.runs === maxV;
        return `
          <rect x="${(cx - barW / 2).toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" fill="${isPeak ? "#9E2A2B" : "#141413"}" />
          <text x="${cx.toFixed(1)}" y="${(y - 6).toFixed(1)}" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="11.5" fill="#141413">${r.runs}</text>
          <text x="${cx.toFixed(1)}" y="${h - 8}" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="11" fill="#72706A">${r.date.slice(5)}</text>`;
      })
      .join("");
    const axis = `<line x1="${padL}" y1="${padT + plotH}" x2="${w - padR}" y2="${padT + plotH}" stroke="#141413" stroke-width="1" />`;
    document.getElementById("daily-chart").innerHTML = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Daily worker throughput">${axis}${bars}</svg>`;
  }

  function renderRoleChart() {
    const roles = DATA.role_stats;
    const maxM = Math.max(...roles.map((r) => r.avg_minutes), 1);
    document.getElementById("role-chart").innerHTML =
      `<div class="bar-ledger">` +
      roles
        .map((r) => {
          const pct = Math.max(3, (100 * r.avg_minutes) / maxM).toFixed(1);
          const cls = r.role === "prove" || r.role === "draft" ? "accent" : r.role.startsWith("redteam") || r.role.startsWith("referee") ? "slate" : "muted";
          return `
            <div class="bar-row compact">
              <span class="bar-label">${esc(r.role)}</span>
              <div class="bar-track"><div class="bar-fill ${cls}" style="width:${pct}%"></div></div>
              <span class="bar-val">${r.avg_minutes}m · ${r.total_hours}h</span>
            </div>`;
        })
        .join("") +
      `</div>`;
  }

  function renderUnitTable() {
    const { lang } = getState();
    const s = DATA.unit_economics.standard;
    const h = DATA.unit_economics.high;
    const rows = [
      { label: lang === "en" ? `Standard Track (L1–L2, n=${s.count}) · Median` : `标准档（L1–L2，n=${s.count}）· 中位数`, runs: s.median_runs, min: s.median_minutes, u: s.median_uncached, c: s.median_cached, o: s.median_output },
      { label: lang === "en" ? `Standard Track (L1–L2, n=${s.count}) · Mean` : `标准档（L1–L2，n=${s.count}）· 均值`, runs: s.mean_runs, min: s.mean_minutes, u: s.mean_uncached, c: s.mean_cached, o: s.mean_output },
      { label: lang === "en" ? `High Track (L3 Flagship, n=${h.count}) · Median` : `冲击档（L3 顶刊，n=${h.count}）· 中位数`, runs: h.median_runs, min: h.median_minutes, u: h.median_uncached, c: h.median_cached, o: h.median_output },
      { label: lang === "en" ? `High Track (L3 Flagship, n=${h.count}) · Mean` : `冲击档（L3 顶刊，n=${h.count}）· 均值`, runs: h.mean_runs, min: h.mean_minutes, u: h.mean_uncached, c: h.mean_cached, o: h.mean_output },
    ];
    const th =
      lang === "en"
        ? ["Cohort", "Runs", "Worker Min", "Uncached In", "Cached In", "Output", "Est. Cost (Cached)", "No-Cache Equiv."]
        : ["组别", "调用数", "耗时(分)", "未命中输入", "缓存输入", "输出", "等价成本(含缓存)", "无缓存等价"];

    document.getElementById("unit-table-wrap").innerHTML = `
      <table class="data-table stack-table">
        <thead><tr>
          <th>${th[0]}</th><th class="num">${th[1]}</th><th class="num">${th[2]}</th>
          <th class="num">${th[3]}</th><th class="num">${th[4]}</th><th class="num">${th[5]}</th>
          <th class="num">${th[6]}</th><th class="num">${th[7]}</th>
        </tr></thead>
        <tbody>
          ${rows
            .map((r) => {
              const usd = calcUsd(r.u, r.c, r.o, true);
              const usdNo = calcUsd(r.u, r.c, r.o, false);
              return `<tr>
                <td class="cell-head">${esc(r.label)}</td>
                <td class="num mono" data-label="${th[1]}">${r.runs}</td>
                <td class="num mono" data-label="${th[2]}">${r.min}m</td>
                <td class="num mono" data-label="${th[3]}">${fmtTok(r.u)}</td>
                <td class="num mono" data-label="${th[4]}">${fmtTok(r.c)}</td>
                <td class="num mono" data-label="${th[5]}">${fmtTok(r.o)}</td>
                <td class="num mono cost-hi" data-label="${th[6]}">$${usd.toFixed(2)}</td>
                <td class="num mono muted" data-label="${th[7]}">$${usdNo.toFixed(2)}</td>
              </tr>`;
            })
            .join("")}
        </tbody>
      </table>`;
  }

  function renderRoleTable() {
    const { lang } = getState();
    const th =
      lang === "en"
        ? ["Role", "Runs", "Success", "Avg Min", "Avg Uncached", "Avg Cached", "Avg Output", "Est. $/Run"]
        : ["角色", "调用次数", "成功率", "均耗时", "均未命中输入", "均缓存输入", "均输出", "均等价成本"];
    document.getElementById("role-table-wrap").innerHTML = `
      <table class="data-table stack-table">
        <thead><tr>
          <th>${th[0]}</th><th class="num">${th[1]}</th><th class="num">${th[2]}</th>
          <th class="num">${th[3]}</th><th class="num">${th[4]}</th><th class="num">${th[5]}</th>
          <th class="num">${th[6]}</th><th class="num">${th[7]}</th>
        </tr></thead>
        <tbody>
          ${DATA.role_stats
            .map((r) => {
              const usd = calcUsd(r.avg_uncached, r.avg_cached, r.avg_output, true);
              return `<tr>
                <td class="cell-head mono">${esc(r.role)}</td>
                <td class="num mono" data-label="${th[1]}">${fmtInt(r.runs)}</td>
                <td class="num mono" data-label="${th[2]}">${r.ok_rate}%</td>
                <td class="num mono" data-label="${th[3]}">${r.avg_minutes}m</td>
                <td class="num mono" data-label="${th[4]}">${fmtTok(r.avg_uncached)}</td>
                <td class="num mono" data-label="${th[5]}">${fmtTok(r.avg_cached)}</td>
                <td class="num mono" data-label="${th[6]}">${fmtTok(r.avg_output)}</td>
                <td class="num mono" data-label="${th[7]}">$${usd.toFixed(2)}</td>
              </tr>`;
            })
            .join("")}
        </tbody>
      </table>`;
  }

  window.__AR_PART2 = { calcUsd, renderPresets, renderCacheSavings, renderDailyChart, renderRoleChart, renderUnitTable, renderRoleTable };
})();

(() => {
  const DATA = window.AUTORESEARCH_DATA;
  const P1 = window.__AR_PART1;
  if (!DATA || !P1) return;
  const { esc, getState } = P1;

  const REPO_BLOB = "https://github.com/NonoKing123456/autoresearch-math/blob/main/";
  const REPO_TREE = "https://github.com/NonoKing123456/autoresearch-math/tree/main/";

  const TIER_LADDER = [
    {
      tier: "L5", oa: "7.9 – 15.4", count: "0",
      en: { def: "Apex of all mathematics (once-in-years breakthroughs)", journals: "Annals of Math., Acta Math., JAMS, Inventiones, IHÉS", metrics: "Math Top 4/5 · JCR Q1 (Top ~1%) · CAS 1区 Top · MCQ Top 1%" },
      zh: { def: "全数学最顶尖（数年一遇的突破）", journals: "Annals of Math., Acta Math., JAMS, Inventiones, IHÉS", metrics: "数学四大/五大 · JCR Q1（前 ~1%）· 中科院 1 区 Top · MCQ 前 1%" },
    },
    {
      tier: "L4", oa: "3.0 – 7.6", count: "0",
      en: { def: "Top general journals & apex subfield flagships", journals: "Duke Math. J., CPAM, JEMS, GAFA, JCTB, Ann. Probab., PTRF, J. ACM", metrics: "Math Tier-1 · JCR Q1 (Top ~3–5%) · CAS 1区 Top · CCF-A (J. ACM)" },
      zh: { def: "顶尖综合刊 / 各方向最高专业顶刊", journals: "Duke Math. J., CPAM, JEMS, GAFA, JCTB, Ann. Probab., PTRF, J. ACM", metrics: "数学一流/顶刊 · JCR Q1（前 ~3–5%）· 中科院 1 区 Top · CCF-A" },
    },
    {
      tier: "L3", oa: "1.7 – 6.0", count: `${DATA.overview.l3_zenodo} (3 sub.)`,
      en: { def: "Strong general & premier subfield flagships (High Track target)", journals: "Adv. Math., Trans. AMS, Math. Ann., JCTA, SINUM, SIMAX, MOR, IEEE TIT, SICOMP, DCG", metrics: "Strong Q1 / Flagship · JCR Q1 (Top ~5–15%) · CAS 1–2区 Top · CCF-A" },
      zh: { def: "强综合刊 / 各方向公认一流专业旗舰（冲击档目标）", journals: "Adv. Math., Trans. AMS, Math. Ann., JCTA, SINUM, SIMAX, MOR, IEEE TIT, SICOMP, DCG", metrics: "强 Q1 / 学科旗舰 · JCR Q1（前 ~5–15%）· 中科院 1–2 区 Top · CCF-A" },
    },
    {
      tier: "L2", oa: "1.0 – 3.4", count: `${DATA.overview.l2_zenodo} (7 sub.)`,
      en: { def: "Solid mainstream respected specialist journals (Standard Track core)", journals: "PAMS, BIT Numer. Math., Eur. J. Combin., E-JC, JTP, LAA, ORL, SIDMA, Algorithmica, DCC", metrics: "Mainstream SCI Specialist · JCR Q1–Q2 (Q3 in low-IF pure math) · CAS 2–3区 · CCF-B" },
      zh: { def: "各方向主流、受尊重的专业刊（标准档主力）", journals: "PAMS, BIT Numer. Math., Eur. J. Combin., E-JC, JTP, LAA, ORL, SIDMA, Algorithmica, DCC", metrics: "扎实 SCI 专业刊 · JCR Q1–Q2（低引纯数 Q3）· 中科院 2–3 区 · CCF-B" },
    },
    {
      tier: "L1", oa: "0.6 – 3.0", count: `${DATA.overview.l1_zenodo} (1 sub.)`,
      en: { def: "Reputable broad-scope specialist & short-note journals", journals: "Discrete Math., Stat. Probab. Lett., JMAA, TCS, JCAM, Appl. Math. Lett., Arch. Math.", metrics: "Reputable SCI/SCIE · JCR Q2–Q3 (Q1 in applied niches) · CAS 3–4区 · CCF-B/C" },
      zh: { def: "有声誉、接收面较宽的正规专业刊 / 短文刊", journals: "Discrete Math., Stat. Probab. Lett., JMAA, TCS, JCAM, Appl. Math. Lett., Arch. Math.", metrics: "正规 SCI/SCIE · JCR Q2–Q3（应用类可达 Q1）· 中科院 3–4 区 · CCF-B/C" },
    },
    {
      tier: "L0", oa: "varies", count: "0",
      en: { def: "Other legitimate peer-reviewed non-predatory journals", journals: "Unlisted peer-reviewed journals (predatory / pay-to-publish strictly banned)", metrics: "SCIE / ESCI / Scopus / MathSciNet peer-reviewed baseline" },
      zh: { def: "其他正规同行评审期刊（严格禁投掠夺性/收费即发刊物）", journals: "表外非掠夺性正规同行评审期刊", metrics: "SCIE / ESCI / Scopus / MathSciNet 同行评审底线" },
    },
  ];

  const CODE_MODULES = [
    { path: "autoresearch/ar.py", tree: false, en: ["Five-gate state machine & CLI", "Enforces evidence contracts, WIP limits, breadth caps, and no-premature-LaTeX lint."], zh: ["五关状态机与主控 CLI", "强制执行关口证据校验、在研 WIP 上限、期刊广度约束与禁止过早写 LaTeX 检查。"] },
    { path: "autoresearch/autopilot.py", tree: false, en: ["Concurrent autonomous scheduler", "Runs up to 16 isolated workers in parallel across active projects with automatic recovery."], zh: ["多路并发自动调度器", "按项目状态机自动推进多路并发隔离 Worker，支持自动重试与失败熔断。"] },
    { path: "autoresearch/worker_runner.py", tree: false, en: ["Model-agnostic worker adapter", "Zero hardcoded vendor SDKs; connects any LLM/CLI via AUTORESEARCH_WORKER_CMD."], zh: ["模型无关工作节点适配器", "零绑定厂商 SDK 或私有模型，通过环境变量 AUTORESEARCH_WORKER_CMD 接入任意推理后端。"] },
    { path: "autoresearch/precedent_gate.py", tree: false, en: ["Gate-0 literature collision check", "Queries Crossref and arXiv to flag prior proofs or trivial reductions before proving."], zh: ["Gate 0 文献查重工具", "自动检索 Crossref 与 arXiv，在投入证明算力前排查已有覆盖或平凡归约。"] },
    { path: "autoresearch/venue_benchmark.py", tree: false, en: ["Gate-3 Crossref journal sampler", "Fetches >=5 recent 2024–2026 published papers per candidate journal for empirical calibration."], zh: ["Gate 3 真实论文基准拉取", "从 Crossref 按 ISSN 拉取目标期刊 >=5 篇近期真论文用于同行分量校准。"] },
    { path: "autoresearch/check_latex.py", tree: false, en: ["Gate-4 LaTeX & prose linter", "Compiles LaTeX cleanly, checking overfull boxes, undefined refs, and internal-jargon leaks."], zh: ["Gate 4 LaTeX 编译与行文质检", "校验零报错编译、0 overfull、0 未定义引用，并拦截内部自审术语泄漏。"] },
    { path: "autoresearch/export_zenodo_batch.py", tree: false, en: ["Neutral preprint exporter", "Converts journal-class manuscripts into clean standalone preprints with verified bibliographies."], zh: ["中性预印本批量转换器", "将各期刊专有模板稿件转为统一中性预印本并校验参考文献与零泄漏。"] },
    { path: "autoresearch/schemas", tree: true, en: ["11 JSON verdict schemas", "Strict machine-readable contracts for redteam, verify, calibrate, referee, and referee_draft."], zh: ["11 套 JSON 裁决契约", "规范红队、独立验算、定级、模拟审稿与稿后复审的结构化输出格式。"] },
    { path: "autoresearch/prompts", tree: true, en: ["11 isolated role specifications", "Cold adversarial prompts separating proof discovery, verification, calibration, and drafting."], zh: ["11 套隔离角色提示词", "彻底隔离证明、验算、冷红队、期刊校准与学术写作上下文。"] },
  ];

  const INVARIANTS = [
    {
      en: ["Single Source of Truth", "All project states, gate verdicts, and audit trails live in autoresearch/registry.json and history.jsonl. Dashboard summaries are generated programmatically."],
      zh: ["单一事实来源", "全部项目状态、关口裁决与变更日志均写入 registry.json 与 history.jsonl，看板由脚本自动生成，杜绝手写漂移。"],
    },
    {
      en: ["No Premature LaTeX", "ar.py lint treats any .tex file created before Gate 2 (verification + red-team) and Gate 3 (venue calibration) PASS as a hard error."],
      zh: ["禁止过早写 LaTeX", "ar.py lint 强制拦截在 Gate 2（独立验证+红队）与 Gate 3（期刊校准）双双通过前出现的任何 .tex 文件。"],
    },
    {
      en: ["Dual-Model Cold Red-Team", "High-track claims pass independent code re-implementation plus two isolated cold adversarial reviews across distinct reasoning models."],
      zh: ["双模型冷红队", "冲击档成果必须同时通过独立代码重写验算以及两轮异构模型的完全隔离冷红队审查。"],
    },
    {
      en: ["Benchmark-Anchored Venues", "No journal is selected from generic Aims & Scope. Calibration compares proof depth against >=5 real 2024–2026 Crossref papers per candidate journal across >=2 publishers."],
      zh: ["真实论文基准定级", "绝不凭泛泛征稿范围选刊；必须拉取 >=2 家出版商、每刊 >=5 篇近期真论文逐篇比对，并受每刊 <=2 篇广度上限约束。"],
    },
    {
      en: ["Closed-Loop Post-Draft Referee", "Whenever Gate 3 mock referee raises any major concern, Gate 4 feeds the checklist into drafting and blocks bundling until referee_draft clears major_concerns to zero on the finished LaTeX."],
      zh: ["稿后严审闭环", "凡 Gate 3 模拟严审存在重大意见，Gate 4 强制将修改清单注入写稿并在成稿后执行 referee_draft，直至重大意见清零才放行打包。"],
    },
    {
      en: ["Human Sign-Off & Audit Guide", "Every manuscript ships with an Author 20-Minute Verification Guide highlighting the 3–5 hardest proof steps and exact rerun commands. External publications require explicit human authorization."],
      zh: ["人类作者 20 分钟复核制", "每篇论文均附带《20 分钟作者审阅指南》标注核心证明难点与可复现命令；所有期刊投稿与预印本发布均由人工显式授权执行。"],
    },
  ];

  function renderTierLadder() {
    const { lang } = getState();
    const th =
      lang === "en"
        ? ["Tier & Definition", "Representative Journals", "Academic Metrics (Approx.)", "OpenAlex 2yr", "Corpus"]
        : ["等级与定位", "代表性期刊", "常见学术指标对应", "OpenAlex 2年均引", "本库已发"];
    document.getElementById("tier-ladder-wrap").innerHTML = `
      <table class="data-table stack-table">
        <thead><tr>
          <th>${th[0]}</th><th>${th[1]}</th><th>${th[2]}</th><th class="num">${th[3]}</th><th class="num">${th[4]}</th>
        </tr></thead>
        <tbody>
          ${TIER_LADDER.map((row) => {
            const t = row[lang];
            const tagCls = row.tier === "L3" || row.tier === "L2" || row.tier === "L1" ? row.tier : "";
            return `<tr>
              <td class="cell-head"><span class="tier-tag ${tagCls}">${row.tier}</span> <span style="margin-left:6px;font-family:var(--serif);font-size:0.98rem">${esc(t.def)}</span></td>
              <td data-label="${lang === "en" ? "Journals" : "代表期刊"}" style="font-size:0.83rem;color:var(--ink-2)">${esc(t.journals)}</td>
              <td data-label="${lang === "en" ? "Metrics" : "学术指标"}" style="font-size:0.82rem;color:var(--ink-2)">${esc(t.metrics)}</td>
              <td class="num mono" data-label="${th[3]}" style="white-space:nowrap;font-size:0.8rem">${esc(row.oa)}</td>
              <td class="num mono" data-label="${th[4]}" style="white-space:nowrap;font-size:0.8rem;${row.tier === "L3" ? "color:var(--accent);font-weight:600" : ""}">${esc(row.count)}</td>
            </tr>`;
          }).join("")}
        </tbody>
      </table>`;
  }

  function renderCodebase() {
    const { lang } = getState();
    const th = lang === "en" ? ["Module", "Role", "Responsibility"] : ["模块路径", "定位", "核心职责"];
    document.getElementById("code-table-wrap").innerHTML = `
      <table class="data-table stack-table">
        <thead><tr><th>${th[0]}</th><th>${th[1]}</th><th>${th[2]}</th></tr></thead>
        <tbody>
          ${CODE_MODULES.map((m) => {
            const [role, desc] = m[lang];
            const href = (m.tree ? REPO_TREE : REPO_BLOB) + m.path;
            return `<tr>
              <td class="cell-head"><a class="code-path" href="${href}" target="_blank" rel="noopener">${esc(m.path)}${m.tree ? "/" : ""}</a></td>
              <td data-label="${th[1]}" style="font-weight:500;white-space:nowrap">${esc(role)}</td>
              <td data-label="${th[2]}" style="color:var(--ink-2);font-size:0.86rem">${esc(desc)}</td>
            </tr>`;
          }).join("")}
        </tbody>
      </table>`;
  }

  function renderInvariants() {
    const { lang } = getState();
    document.getElementById("invariants-list").innerHTML = INVARIANTS.map((item, idx) => {
      const [title, desc] = item[lang];
      return `<li><div class="inv-head"><span class="inv-idx">0${idx + 1}</span><span class="inv-title">${esc(title)}</span></div><p>${esc(desc)}</p></li>`;
    }).join("");
  }

  window.__AR_PART3 = { renderTierLadder, renderCodebase, renderInvariants };
})();

(() => {
  const DATA = window.AUTORESEARCH_DATA;
  const P1 = window.__AR_PART1;
  const P2 = window.__AR_PART2;
  const P3 = window.__AR_PART3;
  if (!DATA || !P1 || !P2 || !P3) return;

  const { I18N, esc, fmtTok, renderHeroLedger, renderGates, renderFunnel, getState, setState } = P1;
  const { calcUsd, renderPresets, renderCacheSavings, renderDailyChart, renderRoleChart, renderUnitTable, renderRoleTable } = P2;
  const { renderTierLadder, renderCodebase, renderInvariants } = P3;

  const TIER_RANK = { L3: 3, L2: 2, L1: 1, L0: 0 };
  const BUCKET_EN = {
    "几何": "Geometry",
    "分析/特殊函数": "Analysis & Special Functions",
    "博弈/社会选择": "Game Theory & Social Choice",
    "数值": "Numerical Analysis",
    "数论": "Number Theory",
    "概率/统计": "Probability & Statistics",
    "组合/图论": "Combinatorics & Graph Theory",
    "编码/设计/有限域": "Coding, Designs & Finite Fields",
    "运筹/优化": "Operations Research & Optimization",
  };
  const fmtBucket = (b, curLang) => (curLang === "en" ? BUCKET_EN[b] || b : b);

  function typesetMath(el) {
    if (!el || typeof window.renderMathInElement !== "function") return;
    try {
      window.renderMathInElement(el, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "$", right: "$", display: false },
          { left: "\\(", right: "\\)", display: false },
        ],
        throwOnError: false,
      });
    } catch (_) {}
  }

  function renderCorpusControls() {
    const { lang, activeTier, activeBucket, activeSort } = getState();
    const p = DATA.papers;
    const tabs = [
      { id: "ALL", label: lang === "en" ? `All (${p.length})` : `全部 (${p.length})` },
      { id: "L3", label: `L3 (${p.filter((x) => x.tier === "L3").length})` },
      { id: "L2", label: `L2 (${p.filter((x) => x.tier === "L2").length})` },
      { id: "L1", label: `L1 (${p.filter((x) => x.tier === "L1").length})` },
      { id: "SUBMITTED", label: lang === "en" ? `Submitted (${p.filter((x) => x.status === "Submitted").length})` : `已投期刊 (${p.filter((x) => x.status === "Submitted").length})` },
      { id: "CODE", label: lang === "en" ? `With Code (${p.filter((x) => x.has_code).length})` : `含代码 (${p.filter((x) => x.has_code).length})` },
    ];
    const wrap = document.getElementById("tier-tabs");
    wrap.innerHTML = tabs
      .map((t) => `<button type="button" class="filter-tab ${t.id === activeTier ? "active" : ""}" data-tier="${t.id}" role="tab" aria-selected="${t.id === activeTier}">${esc(t.label)}</button>`)
      .join("");
    wrap.querySelectorAll(".filter-tab").forEach((b) => {
      b.addEventListener("click", () => {
        setState({ activeTier: b.dataset.tier, openPaperId: null });
        renderCorpusControls();
        renderCorpusTable();
      });
    });

    const buckets = Array.from(new Set(p.map((x) => x.bucket))).sort((a, b) => fmtBucket(a, lang).localeCompare(fmtBucket(b, lang)));
    const sel = document.getElementById("bucket-filter");
    sel.innerHTML =
      `<option value="ALL">${lang === "en" ? "All fields" : "全部学科"}</option>` +
      buckets.map((b) => `<option value="${esc(b)}" ${b === activeBucket ? "selected" : ""}>${esc(fmtBucket(b, lang))}</option>`).join("");

    const sorts =
      lang === "en"
        ? [
            ["tier", "Sort: Tier (L3 → L1)"],
            ["date", "Sort: Newest Date"],
            ["minutes", "Sort: Compute Time"],
            ["runs", "Sort: Worker Runs"],
            ["refs", "Sort: References"],
          ]
        : [
            ["tier", "排序：等级 (L3 → L1)"],
            ["date", "排序：最新发布"],
            ["minutes", "排序：算力耗时"],
            ["runs", "排序：调用次数"],
            ["refs", "排序：参考文献数"],
          ];
    document.getElementById("sort-select").innerHTML = sorts
      .map(([v, lbl]) => `<option value="${v}" ${v === activeSort ? "selected" : ""}>${esc(lbl)}</option>`)
      .join("");
  }

  function formatCitation(x) {
    const yr = (x.published_date || "2026").slice(0, 4);
    return `Yiheng Fang (${yr}). ${x.title}. Zenodo. https://doi.org/${x.doi}`;
  }

  function renderCorpusTable() {
    const { lang, activeTier, activeBucket, activeSort, searchQuery, openPaperId } = getState();
    const q = searchQuery.trim().toLowerCase();
    const filtered = DATA.papers
      .filter((x) => {
        if (activeTier === "L3" && x.tier !== "L3") return false;
        if (activeTier === "L2" && x.tier !== "L2") return false;
        if (activeTier === "L1" && x.tier !== "L1") return false;
        if (activeTier === "SUBMITTED" && x.status !== "Submitted") return false;
        if (activeTier === "CODE" && !x.has_code) return false;
        if (activeBucket !== "ALL" && x.bucket !== activeBucket) return false;
        if (q) {
          const hay = `${x.title} ${x.venue} ${x.doi} ${x.domain} ${x.bucket} ${fmtBucket(x.bucket, "en")} ${x.id}`.toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      })
      .sort((a, b) => {
        if (activeSort === "date") return String(b.published_date).localeCompare(String(a.published_date)) || (TIER_RANK[b.tier] - TIER_RANK[a.tier]);
        if (activeSort === "minutes") return (b.worker_minutes || 0) - (a.worker_minutes || 0);
        if (activeSort === "runs") return (b.runs || 0) - (a.runs || 0);
        if (activeSort === "refs") return (b.bib_count || 0) - (a.bib_count || 0);
        return (TIER_RANK[b.tier] - TIER_RANK[a.tier]) || (b.status === "Submitted" ? 1 : 0) - (a.status === "Submitted" ? 1 : 0) || a.title.localeCompare(b.title);
      });

    document.getElementById("corpus-count").textContent =
      lang === "en"
        ? `Showing ${filtered.length} of ${DATA.papers.length} published Zenodo preprints`
        : `显示 ${filtered.length} / ${DATA.papers.length} 篇已发布 Zenodo 预印本`;

    const th =
      lang === "en"
        ? ["Tier", "Title & Target Venue", "Field", "Status", "Zenodo DOI", "Compute"]
        : ["等级", "论文标题与目标期刊", "领域", "状态", "Zenodo DOI", "实测算力"];

    const body = filtered
      .map((x) => {
        const isOpen = x.id === openPaperId;
        const usd = calcUsd(x.uncached_tokens, x.cached_tokens, x.output_tokens, true);
        const stTxt = lang === "en" ? x.status : x.status === "Submitted" ? "已投期刊" : "预印本";
        const stCls = x.status === "Submitted" ? "sub" : "pre";
        const doiShort = x.doi.replace("10.5281/", "");
        const row = `
          <tr class="paper-row ${isOpen ? "open" : ""}" data-id="${esc(x.id)}">
            <td class="col-meta-mobile">
              <span class="tier-tag ${esc(x.tier)}">${esc(x.tier)}</span>
              <span class="only-mobile">
                <span class="status-mark ${stCls}">${esc(stTxt)}</span>
                <span class="muted" style="font-size:0.74rem">${esc(fmtBucket(x.bucket, lang))}</span>
              </span>
            </td>
            <td>
              <span class="paper-title">${esc(x.title)}</span>
              <span class="paper-sub">${esc(x.venue)}${x.has_code ? (lang === "en" ? " · Verified code" : " · 含验证代码") : ""}</span>
            </td>
            <td class="col-hide-m" style="white-space:nowrap;font-size:0.8rem;color:var(--ink-2)">${esc(fmtBucket(x.bucket, lang))}</td>
            <td class="col-hide-m" style="white-space:nowrap"><span class="status-mark ${stCls}">${esc(stTxt)}</span></td>
            <td class="col-doi-row mono" style="white-space:nowrap;font-size:0.78rem">
              <a href="${esc(x.zenodo_url)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">${esc(doiShort)}</a>
              <span class="only-mobile muted">${x.runs}r · ${x.worker_minutes}m</span>
            </td>
            <td class="col-hide-m num mono" style="white-space:nowrap;font-size:0.78rem">${x.runs}r · ${x.worker_minutes}m</td>
          </tr>`;
        if (!isOpen) return row;
        return (
          row +
          `<tr class="detail-row"><td colspan="6">
            <div class="detail-grid">
              <div>
                <p class="detail-abstract">${esc(x.abstract)}</p>
                <div class="detail-links">
                  <a href="${esc(x.zenodo_url)}" target="_blank" rel="noopener">Zenodo: ${esc(x.doi)}</a>
                  <a href="papers/${esc(x.id)}.html">${lang === "en" ? "Static Page & BibTeX" : "独立静态页 / BibTeX"}</a>
                  ${x.hal_url ? `<a href="${esc(x.hal_url)}" target="_blank" rel="noopener">HAL: ${esc(x.hal_id)}</a>` : ""}
                  <button type="button" class="copy-btn" data-cite="${esc(formatCitation(x))}">${lang === "en" ? "Copy Citation" : "复制引用"}</button>
                  <span class="muted">Refs: ${x.bib_count}</span>
                  ${x.msc ? `<span class="muted">MSC: ${esc(x.msc)}</span>` : ""}
                </div>
              </div>
              <dl class="detail-kv">
                <div><dt>${lang === "en" ? "Track" : "轨道"}</dt><dd>${esc(x.track)}</dd></div>
                <div><dt>${lang === "en" ? "Published" : "发布日期"}</dt><dd>${esc(x.published_date)}</dd></div>
                <div><dt>${lang === "en" ? "Worker Runs" : "调用次数"}</dt><dd>${x.runs}</dd></div>
                <div><dt>${lang === "en" ? "Worker Time" : "算力耗时"}</dt><dd>${x.worker_minutes} min</dd></div>
                <div><dt>${lang === "en" ? "Uncached In" : "未命中输入"}</dt><dd>${fmtTok(x.uncached_tokens)}</dd></div>
                <div><dt>${lang === "en" ? "Cached In" : "缓存输入"}</dt><dd>${fmtTok(x.cached_tokens)}</dd></div>
                <div><dt>${lang === "en" ? "Output" : "输出 Token"}</dt><dd>${fmtTok(x.output_tokens)}</dd></div>
                <div><dt>${lang === "en" ? "Est. Cost" : "等价成本"}</dt><dd style="color:var(--accent);font-weight:600">$${usd.toFixed(2)}</dd></div>
              </dl>
            </div>
          </td></tr>`
        );
      })
      .join("");

    const corpusWrap = document.getElementById("corpus-table-wrap");
    corpusWrap.innerHTML = `
      <table class="data-table corpus-table">
        <thead><tr>
          <th>${th[0]}</th><th>${th[1]}</th><th>${th[2]}</th><th>${th[3]}</th><th>${th[4]}</th><th class="num">${th[5]}</th>
        </tr></thead>
        <tbody>${body}</tbody>
      </table>`;
    typesetMath(corpusWrap);

    document.querySelectorAll("tr.paper-row").forEach((tr) => {
      tr.addEventListener("click", () => {
        const id = tr.dataset.id;
        setState({ openPaperId: getState().openPaperId === id ? null : id });
        renderCorpusTable();
      });
    });

    document.querySelectorAll(".copy-btn").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const text = btn.dataset.cite || "";
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).catch(() => {});
        }
        const orig = btn.textContent;
        btn.classList.add("copied");
        btn.textContent = getState().lang === "en" ? "Copied" : "已复制";
        setTimeout(() => {
          btn.classList.remove("copied");
          btn.textContent = orig;
        }, 1600);
      });
    });
  }

  function applyI18n() {
    const { lang } = getState();
    document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      if (I18N[lang][k]) el.textContent = I18N[lang][k];
    });
    document.getElementById("lang-toggle").textContent = lang === "en" ? "中文" : "EN";
    document.getElementById("search-input").placeholder = lang === "en" ? "Search title, journal, DOI..." : "搜索标题、期刊、DOI...";
  }

  function rerenderCost() {
    renderCacheSavings();
    renderUnitTable();
    renderRoleTable();
    renderCorpusTable();
  }

  function renderAll() {
    applyI18n();
    renderHeroLedger();
    renderGates();
    renderFunnel();
    renderDailyChart();
    renderRoleChart();
    renderPresets(rerenderCost);
    renderCacheSavings();
    renderUnitTable();
    renderRoleTable();
    renderTierLadder();
    renderCorpusControls();
    renderCorpusTable();
    renderCodebase();
    renderInvariants();
  }

  function initScrollAndNav() {
    const bar = document.getElementById("read-progress");
    const updateProgress = () => {
      const doc = document.documentElement;
      const max = Math.max(1, doc.scrollHeight - window.innerHeight);
      const pct = Math.min(100, Math.max(0, (window.scrollY / max) * 100));
      if (bar) bar.style.width = pct.toFixed(1) + "%";
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    updateProgress();

    const sections = Array.from(document.querySelectorAll("main section[id]"));
    const navLinks = Array.from(document.querySelectorAll("a[data-sec]"));
    const setActive = (id) => {
      navLinks.forEach((a) => {
        const hit = a.dataset.sec === id;
        a.classList.toggle("is-active", hit);
        if (hit && a.closest(".mobile-nav")) {
          a.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
        }
      });
    };
    if ("IntersectionObserver" in window && sections.length) {
      const io = new IntersectionObserver(
        (entries) => {
          const visible = entries.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
          if (visible.length) setActive(visible[0].target.id);
        },
        { rootMargin: "-18% 0px -65% 0px", threshold: 0 }
      );
      sections.forEach((s) => io.observe(s));
    }
  }

  document.getElementById("lang-toggle").addEventListener("click", () => {
    setState({ lang: getState().lang === "en" ? "zh" : "en" });
    renderAll();
  });
  ["rate-uncached", "rate-cached", "rate-output"].forEach((id) => {
    document.getElementById(id).addEventListener("input", () => {
      setState({ activePreset: "" });
      renderPresets(rerenderCost);
      rerenderCost();
    });
  });
  document.getElementById("bucket-filter").addEventListener("change", (e) => {
    setState({ activeBucket: e.target.value, openPaperId: null });
    renderCorpusTable();
  });
  document.getElementById("sort-select").addEventListener("change", (e) => {
    setState({ activeSort: e.target.value, openPaperId: null });
    renderCorpusTable();
  });
  document.getElementById("search-input").addEventListener("input", (e) => {
    setState({ searchQuery: e.target.value, openPaperId: null });
    renderCorpusTable();
  });

  renderAll();
  initScrollAndNav();
  window.addEventListener("load", () => typesetMath(document.getElementById("corpus-table-wrap")));
})();
