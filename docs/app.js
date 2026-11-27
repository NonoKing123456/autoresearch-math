(() => {
  const DATA = window.AUTORESEARCH_DATA;
  if (!DATA) return;

  let lang = "en";
  let activeGate = 0;
  let activeTier = "ALL";
  let activeBucket = "ALL";
  let searchQuery = "";
  let openPaperId = null;

  const OV = DATA.overview;
  const UE = DATA.unit_economics;
  const I18N = {
    en: {
      nav_arch: "Architecture",
      nav_econ: "Throughput & Cost",
      nav_tiers: "Tier Ladder",
      nav_corpus: "Zenodo Corpus",
      nav_inv: "Invariants",
      hero_eyebrow: "MONOGRAPH & SYSTEM REPORT · NOVEMBER 2026",
      hero_title: "Evidence-Gated Autonomous Mathematical Research",
      hero_lead:
        "AutoResearch 2.0 is a deterministic five-gate orchestration system that takes open mathematical problems from literature triage to independently verified proofs, benchmark-calibrated journal manuscripts, and archived Zenodo preprints. Every gate advances strictly on machine-checkable artifacts rather than model self-reports.",
      hero_cta_corpus: `Browse ${OV.zenodo_published} Zenodo Preprints`,
      hero_cta_cost: "Inspect Per-Paper Cost",
      ledger_title: "EMPIRICAL LEDGER",
      arch_title: "Five-Gate Pipeline & Dual-Track Architecture",
      arch_sub:
        "A Director orchestrates isolated Codex workers (gpt-6.2-sol and gpt-6.2-astra) across five strict state-machine gates. Standard Track targets solid specialist venues (L1–L2); High Track adds multi-round proving, weight checks, dual-model cold red-teaming, and pre/post-draft mock refereeing for L3+ flagships.",
      funnel_title: "Portfolio Conversion Funnel",
      econ_title: "Throughput, Cache Mechanics & Per-Paper Cost",
      econ_sub:
        `Measured directly across ${OV.total_worker_runs.toLocaleString("en-US")} logged worker invocations (${OV.total_worker_hours} worker-hours, ${OV.success_rate_pct}% completion rate) running up to ${OV.max_parallel_workers} concurrent jobs. Long-context prompt prefix caching averaged ${OV.cache_hit_pct}% across ${(OV.total_input_tokens / 1e9).toFixed(2)} billion input tokens, cutting effective input cost by an order of magnitude.`,
      daily_title: "Daily Worker Throughput",
      daily_unit: "runs / day",
      role_title: "Compute Time by Worker Role",
      role_unit: "mean min · total hrs",
      calc_title: "Per-Paper Unit Economics (Observed Tokens)",
      calc_sub:
        `Token medians and means are computed from all ${OV.zenodo_published} published Zenodo papers (${UE.standard.count} Standard Track, ${UE.high.count} High Track). Adjust $/1M token rates below to evaluate equivalent API spend under any pricing schedule.`,
      rate_uncached: "Uncached in ($/1M)",
      rate_cached: "Cached in ($/1M)",
      rate_output: "Output ($/1M)",
      role_table_title: "Per-Role Execution Telemetry",
      tiers_title: "Journal Tier Ladder (L0–L5) & Academic Benchmarks",
      tiers_sub:
        "All papers are calibrated against a frozen ladder of 100+ peer-reviewed mathematics journals across 12 fields. Because pure mathematics has long citation half-lives, tiers anchor to community standing and Gate-3 paper-to-paper Crossref benchmarks rather than raw 2-year Impact Factor alone.",
      tiers_note:
        "Why raw Impact Factor misleads in mathematics: L3 flagships such as Transactions of the AMS (OpenAlex 2yr-citedness 2.49, h=296) and JCTA (2.34) have lower short-window citation counts than broader L1 applied journals such as JCAM (2.95) or Applied Mathematics Letters (2.86).",
      corpus_title: "Published Zenodo Preprint Corpus",
      corpus_sub:
        `All ${OV.zenodo_published} preprints publicly archived on Zenodo with permanent DOIs (ORCID 0009-0002-0607-1355): ${OV.l3_zenodo} L3, ${OV.l2_zenodo} L2, and ${OV.l1_zenodo} L1, including ${OV.submitted_journals} submitted to ${OV.submitted_journals} distinct journals. Click any row to inspect the abstract, HAL deposit, and exact compute ledger.`,
      inv_title: "Hard Engineering Invariants",
      inv_sub:
        "Six structural rules enforced in code by ar.py to prevent premature formatting, venue inflation, and unverified claims.",
    },
    zh: {
      nav_arch: "流水线架构",
      nav_econ: "产出效率与成本",
      nav_tiers: "L等级标准",
      nav_corpus: "Zenodo 论文总目",
      nav_inv: "工程硬不变量",
      hero_eyebrow: "系统工程报告与预印本目录 · 2026年11月",
      hero_title: "证据门控的自主数学研究流水线",
      hero_lead:
        "AutoResearch 2.0 是一套确定性的五关状态机编排系统，将公开数学问题从文献查重推进至独立代码验算、双模型冷红队审查、真实期刊基准校准、LaTeX 成稿与 Zenodo 预印本归档。每一关均凭落盘证据放行，不采信模型口头自评。",
      hero_cta_corpus: `浏览 ${OV.zenodo_published} 篇 Zenodo 预印本`,
      hero_cta_cost: "查看单篇成本测算",
      ledger_title: "实测总账",
      arch_title: "五关状态机与双轨（标准档 / 冲击档）构造",
      arch_sub:
        "总控（Director）通过 ar.py 与 autopilot.py 调度隔离的 Codex 工作节点（gpt-6.2-sol 与 gpt-6.2-astra）。标准档面向扎实专刊（L1–L2）；冲击档叠加多轮攻坚证明、分量评估、双模型冷红队及稿前/稿后双模拟严审，直指 L3+ 顶刊。",
      funnel_title: "全组合转化漏斗",
      econ_title: "产出效率、前缀缓存机制与单篇成本",
      econ_sub:
        `数据直接汇总自 ${OV.total_worker_runs.toLocaleString("en-US")} 次真实落盘 Worker 调用（累计 ${OV.total_worker_hours} 核时，成功率 ${OV.success_rate_pct}%，最高 ${OV.max_parallel_workers} 路并发）。在 ${(OV.total_input_tokens / 1e9).toFixed(2)}B 输入 Token 中，长上下文前缀缓存命中率达 ${OV.cache_hit_pct}%，将有效输入成本压低近一个数量级。`,
      daily_title: "每日 Worker 吞吐量",
      daily_unit: "次调用 / 天",
      role_title: "各角色平均耗时与总时长",
      role_unit: "均耗时(分) · 总核时",
      calc_title: "单篇论文实测 Token 与等价 API 成本",
      calc_sub:
        `中位数与均值按全部 ${OV.zenodo_published} 篇已发布 Zenodo 论文实测账单计算（标准档 ${UE.standard.count} 篇，冲击档 ${UE.high.count} 篇）。可实时调整下方每百万 Token 单价以测算任意费率下的单篇成本。`,
      rate_uncached: "未命中输入 ($/1M)",
      rate_cached: "缓存输入 ($/1M)",
      rate_output: "输出 ($/1M)",
      role_table_title: "分角色执行明细",
      tiers_title: "L0–L5 期刊分级标准与主流学术指标对照",
      tiers_sub:
        "全部成果统一对照在定级前即冻结的 100+ 本正规数学期刊阶梯（覆盖 12 个学科方向）。每篇论文的 Lx 严格取自 Gate 3 对照目标期刊 >=5 篇 2024–2026 真论文后选定的主投期刊等级，不为迁就单篇结果改档。",
      tiers_note:
        "为何数学领域不能只看影响因子（IF）：纯数学引用周期长达 10–30 年，公认 L3 旗舰如 Trans. AMS（OpenAlex 2年均引 2.49，h=296）与 JCTA（2.34）的短期均引反而低于 L1 应用数值刊如 JCAM（2.95）或 AML（2.86）。",
      corpus_title: "已发布 Zenodo 预印本全集",
      corpus_sub:
        `全部 ${OV.zenodo_published} 篇预印本均已在 Zenodo 正式发布并绑定 ORCID 0009-0002-0607-1355（${OV.l3_zenodo} L3 · ${OV.l2_zenodo} L2 · ${OV.l1_zenodo} L1），其中 ${OV.submitted_journals} 篇已投至 ${OV.submitted_journals} 本互不撞车期刊。点击任意一行可展开摘要、HAL 镜像及该篇实测算力账单。`,
      inv_title: "六条工程硬不变量",
      inv_sub:
        "由编排器 ar.py 在代码层强制执行，彻底杜绝提前套期刊模板、虚高定级与未经独立验证的结论。",
    },
  };

  const GATES = [
    {
      code: "G0",
      en: {
        name: "Triage & Precedent",
        roles: "scout_high · precedent_gate · speedtest",
        summary:
          "Screens open problems from published papers, monographs, or surveys against Crossref, arXiv, and public AI-solved catalogs before spending proving budget.",
        evidence: [
          "precedent_report.json confirms no existing proof or short classical reduction.",
          "Published provenance recorded; erdosproblems.com and AI-mined pools excluded.",
          "High Track runs a 1-hour speedtest to confirm non-trivial depth before committing multi-round budget.",
        ],
        high: "1-hour quick-solve test; central L3+ source required; field-bucket breadth cap (<=40% combinatorics).",
      },
      zh: {
        name: "选题查重与速测",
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
      en: {
        name: "Minimal Viable Proof",
        roles: "prove (xhigh) · weigh",
        summary:
          "Derives a complete, self-contained proof in plain Markdown (PROOF_NOTE.md) with explicit lemmas and computational certificates. No LaTeX journal shell is allowed yet.",
        evidence: [
          "PROOF_NOTE.md states exact hypotheses, theorems, and complete proof steps.",
          "Standard Track kill rule: 2 consecutive failed bridges without a new idea -> PARKED_BLOCKED.",
          "High Track runs iterative prove + weigh cycles (up to 8 rounds) until weight_check.json returns L3_READY or banks a verified L2 result.",
        ],
        high: "Multi-round proving with persistent RESEARCH_LOG.md, optional parallel routes (--route A/B/C), and weigher calibration.",
      },
      zh: {
        name: "最小可行证明",
        roles: "prove (xhigh) · weigh",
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
      en: {
        name: "Dual Verification & Red-Team",
        roles: "verify · redteam · redteam2 (astra)",
        summary:
          "Separates mathematical truth from drafting. Independent code re-implements every finite/exact check from definitions while cold adversarial red-teams try to kill the theorem.",
        evidence: [
          "Track A (verify): fresh exact-rational / interval / exhaustive implementation — forbidden to read author scripts.",
          "Track B (redteam): isolated cold session with zero optimistic framing; must return PASS with 0 FATAL/MAJOR flaws.",
          "High Track requires a second independent cold red-team (redteam2) on a distinct model (gpt-6.2-astra).",
        ],
        high: "Dual-model adversarial audit (gpt-6.2-sol + gpt-6.2-astra) both PASS and newer than PROOF_NOTE.md.",
      },
      zh: {
        name: "双轨独立验证与冷红队",
        roles: "verify · redteam · redteam2 (astra)",
        summary: "将数学正确性彻底隔离于论文写作之前：独立代码从原始定义重写验算，冷红队以“枪毙论文”为唯一目标审查漏洞。",
        evidence: [
          "A 轨（verify）：禁止读取作者脚本，用精确有理数/区间算术或穷举独立重写验算程序。",
          "B 轨（redteam）：完全屏蔽乐观上下文，仅凭证明与文献查错，必须返回 PASS 且 0 致命/重大缺陷。",
          "冲击档强制引入异构模型 gpt-6.2-astra 执行第二轮完全独立的冷红队（redteam2）。",
        ],
        high: "双模型（gpt-6.2-sol + gpt-6.2-astra）独立冷红队双 PASS，且时间戳晚于最新证明。",
      },
    },
    {
      code: "G3",
      en: {
        name: "Benchmark Venue Calibration",
        roles: "venue_benchmark · calibrate · referee",
        summary:
          "Eliminates LLM venue inflation by fetching >=5 real 2024–2026 published papers per candidate journal from Crossref across >=2 publishers and scoring desk-reject risk honestly.",
        evidence: [
          "At least 2 candidate journals from >=2 publishers, each anchored to >=5 Crossref benchmark papers.",
          "Frozen L0–L5 journal ladder (VENUE_TIERS.md); per-journal cap of <=2 in-flight manuscripts.",
          "High Track runs a full journal-specific mock referee report (referee_report.json); REJECT blocks Gate 3.",
        ],
        high: "Full mock referee report against target L3+ journal standards; all major_concerns carried into Gate 4.",
      },
      zh: {
        name: "真实文献基准定级与模拟审稿",
        roles: "venue_benchmark · calibrate · referee",
        summary: "杜绝大模型盲目抬高期刊档次：从 Crossref 拉取至少 2 家出版商、每刊 >=5 篇 2024–2026 真论文逐一比对分量与拒稿风险。",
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
      en: {
        name: "Drafting, Post-Draft Referee & Bundle",
        roles: "draft · referee_draft · bundle · export_zenodo",
        summary:
          "Compiles clean journal LaTeX with verified DOIs, enforces a post-draft referee re-check whenever Gate 3 raised major concerns, and builds clean upload + Zenodo preprint bundles.",
        evidence: [
          "LaTeX builds via TinyTeX with ok=true, 0 overfull hboxes, 0 undefined refs/citations, and clean prose lint.",
          "Post-draft referee (referee_draft) inspects finished main.tex + refs.bib and requires 0 remaining major concerns.",
          "Produces AUTHOR_REVIEW_GUIDE.md (20-min human audit guide), clean journal upload.zip, and neutral Zenodo PDF.",
        ],
        high: "Closed-loop draft -> referee_draft verification until major_concerns == 0 before upload bundling.",
      },
      zh: {
        name: "学术成稿、稿后复审与干净打包",
        roles: "draft · referee_draft · bundle · export_zenodo",
        summary: "按目标期刊模板编译零报错 LaTeX、逐条核实引文 DOI，并对有重大严审意见的高档稿件执行稿后复审，最终输出干净投稿包与预印本。",
        evidence: [
          "本地 TinyTeX 编译满足 ok=true、0 overfull、0 未定义引用，并通过去内部术语与去自毁措辞检查。",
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
    document.getElementById("gate-detail").innerHTML = `
      <div>
        <h4>${g.code} · ${esc(t.name)}</h4>
        <p>${esc(t.summary)}</p>
        <h4>${lang === "en" ? "Machine-Checkable Evidence Contract" : "落盘证据放行条件"}</h4>
        <ul>${t.evidence.map((e) => `<li>${esc(e)}</li>`).join("")}</ul>
      </div>
      <div class="gate-meta-col">
        <h4>${lang === "en" ? "Worker Roles Invoked" : "调用角色"}</h4>
        <p class="mono" style="font-size:0.84rem;color:var(--ink)">${esc(t.roles)}</p>
        <div class="track-split">
          <h4>${lang === "en" ? "High Track (L3+) Addition" : "冲击档（L3+）加强机制"}</h4>
          <p>${esc(t.high)}</p>
        </div>
      </div>`;
  }

  function renderFunnel() {
    const items = DATA.funnel;
    const maxVal = items[0].count;
    const rowH = 30;
    const padL = 210;
    const padR = 64;
    const w = 780;
    const h = items.length * rowH + 12;
    const barW = w - padL - padR;

    const rows = items
      .map((it, i) => {
        const y = i * rowH + 6;
        const bw = Math.max(4, (it.count / maxVal) * barW);
        const pct = Math.round((100 * it.count) / maxVal);
        const fill = i >= 5 ? "#9E2A2B" : i >= 2 ? "#1E3A5F" : "#141413";
        return `
          <text x="${padL - 12}" y="${y + 15}" text-anchor="end" font-family="Inter,sans-serif" font-size="12" fill="#4A4944">${esc(it.stage)}</text>
          <rect x="${padL}" y="${y + 3}" width="${barW}" height="16" fill="#EFECE4" />
          <rect x="${padL}" y="${y + 3}" width="${bw.toFixed(1)}" height="16" fill="${fill}" />
          <text x="${padL + barW + 10}" y="${y + 15}" font-family="JetBrains Mono,monospace" font-size="11.5" fill="#141413">${it.count} (${pct}%)</text>`;
      })
      .join("");

    document.getElementById("funnel-chart").innerHTML = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Pipeline conversion funnel">${rows}</svg>`;
  }

  window.__AR_PART1 = {
    I18N, fmtInt, fmtTok, esc, renderHeroLedger, renderGates, renderFunnel,
    getState: () => ({ lang, activeGate, activeTier, activeBucket, searchQuery, openPaperId }),
    setState: (patch) => {
      if ("lang" in patch) lang = patch.lang;
      if ("activeTier" in patch) activeTier = patch.activeTier;
      if ("activeBucket" in patch) activeBucket = patch.activeBucket;
      if ("searchQuery" in patch) searchQuery = patch.searchQuery;
      if ("openPaperId" in patch) openPaperId = patch.openPaperId;
    },
  };
})();

(() => {
  const DATA = window.AUTORESEARCH_DATA;
  const P1 = window.__AR_PART1;
  if (!DATA || !P1) return;
  const { I18N, fmtInt, fmtTok, esc, renderHeroLedger, renderGates, renderFunnel, getState, setState } = P1;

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
      en: ["Dual-Model Cold Red-Team", "High-track claims pass independent code re-implementation plus two isolated cold adversarial reviews on distinct models (gpt-6.2-sol and gpt-6.2-astra)."],
      zh: ["双模型冷红队", "冲击档成果必须同时通过独立代码重写验算以及两轮异构模型（gpt-6.2-sol 与 gpt-6.2-astra）隔离冷红队审查。"],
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
      en: ["Human Sign-Off & Audit Guide", "Every manuscript ships with an Author 20-Minute Verification Guide highlighting the 3–5 hardest proof steps and exact rerun commands. External submissions require explicit human authorization."],
      zh: ["人类作者 20 分钟复核制", "每篇论文均附带《20 分钟作者审阅指南》标注核心证明难点与可复现命令；所有期刊投稿与预印本发布均由人工显式授权执行。"],
    },
  ];

  function calcUsd(uncached, cached, out, useCache = true) {
    const rU = parseFloat(document.getElementById("rate-uncached").value) || 0;
    const rC = parseFloat(document.getElementById("rate-cached").value) || 0;
    const rO = parseFloat(document.getElementById("rate-output").value) || 0;
    const inCost = useCache ? (uncached * rU + cached * rC) / 1e6 : ((uncached + cached) * rU) / 1e6;
    return inCost + (out * rO) / 1e6;
  }

  function renderDailyChart() {
    const rows = DATA.daily_runs;
    const maxV = Math.max(...rows.map((r) => r.runs), 1);
    const w = 440, h = 210, padB = 34, padT = 24, padL = 16, padR = 16;
    const plotH = h - padB - padT;
    const step = (w - padL - padR) / rows.length;
    const barW = Math.min(48, step * 0.58);

    const bars = rows
      .map((r, i) => {
        const cx = padL + step * i + step / 2;
        const bh = Math.max(3, (r.runs / maxV) * plotH);
        const y = padT + plotH - bh;
        const isPeak = r.runs === maxV;
        return `
          <rect x="${(cx - barW / 2).toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" fill="${isPeak ? "#9E2A2B" : "#141413"}" />
          <text x="${cx.toFixed(1)}" y="${(y - 6).toFixed(1)}" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="11" fill="#141413">${r.runs}</text>
          <text x="${cx.toFixed(1)}" y="${h - 10}" text-anchor="middle" font-family="JetBrains Mono,monospace" font-size="10.5" fill="#72706A">${r.date.slice(5)}</text>`;
      })
      .join("");
    const axis = `<line x1="${padL}" y1="${padT + plotH}" x2="${w - padR}" y2="${padT + plotH}" stroke="#141413" stroke-width="1" />`;
    document.getElementById("daily-chart").innerHTML = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Daily worker throughput">${axis}${bars}</svg>`;
  }

  function renderRoleChart() {
    const roles = DATA.role_stats;
    const maxM = Math.max(...roles.map((r) => r.avg_minutes), 1);
    const rowH = 24, padL = 108, padR = 110, w = 520;
    const h = roles.length * rowH + 8;
    const barW = w - padL - padR;

    const svgRows = roles
      .map((r, i) => {
        const y = i * rowH + 4;
        const bw = Math.max(3, (r.avg_minutes / maxM) * barW);
        const fill = r.role === "prove" || r.role === "draft" ? "#9E2A2B" : r.role.startsWith("redteam") || r.role.startsWith("referee") ? "#1E3A5F" : "#4A4944";
        return `
          <text x="${padL - 8}" y="${y + 13}" text-anchor="end" font-family="JetBrains Mono,monospace" font-size="11" fill="#4A4944">${esc(r.role)}</text>
          <rect x="${padL}" y="${y + 3}" width="${barW}" height="12" fill="#EFECE4" />
          <rect x="${padL}" y="${y + 3}" width="${bw.toFixed(1)}" height="12" fill="${fill}" />
          <text x="${padL + barW + 8}" y="${y + 13}" font-family="JetBrains Mono,monospace" font-size="10.5" fill="#141413">${r.avg_minutes}m · ${r.total_hours}h</text>`;
      })
      .join("");
    document.getElementById("role-chart").innerHTML = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Compute time by role">${svgRows}</svg>`;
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
      <table class="data-table">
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
                <td>${esc(r.label)}</td>
                <td class="num mono">${r.runs}</td>
                <td class="num mono">${r.min}m</td>
                <td class="num mono">${fmtTok(r.u)}</td>
                <td class="num mono">${fmtTok(r.c)}</td>
                <td class="num mono">${fmtTok(r.o)}</td>
                <td class="num mono cost-hi">$${usd.toFixed(2)}</td>
                <td class="num mono muted">$${usdNo.toFixed(2)}</td>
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
      <table class="data-table">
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
                <td class="mono">${esc(r.role)}</td>
                <td class="num mono">${fmtInt(r.runs)}</td>
                <td class="num mono">${r.ok_rate}%</td>
                <td class="num mono">${r.avg_minutes}m</td>
                <td class="num mono">${fmtTok(r.avg_uncached)}</td>
                <td class="num mono">${fmtTok(r.avg_cached)}</td>
                <td class="num mono">${fmtTok(r.avg_output)}</td>
                <td class="num mono">$${usd.toFixed(2)}</td>
              </tr>`;
            })
            .join("")}
        </tbody>
      </table>`;
  }

  function renderCorpusControls() {
    const { lang, activeTier, activeBucket } = getState();
    const p = DATA.papers;
    const tabs = [
      { id: "ALL", label: lang === "en" ? `All (${p.length})` : `全部 (${p.length})` },
      { id: "L3", label: `L3 (${p.filter((x) => x.tier === "L3").length})` },
      { id: "L2", label: `L2 (${p.filter((x) => x.tier === "L2").length})` },
      { id: "L1", label: `L1 (${p.filter((x) => x.tier === "L1").length})` },
      { id: "SUBMITTED", label: lang === "en" ? `Submitted (${p.filter((x) => x.status === "Submitted").length})` : `已投期刊 (${p.filter((x) => x.status === "Submitted").length})` },
      { id: "CODE", label: lang === "en" ? `With Code (${p.filter((x) => x.has_code).length})` : `含验证代码 (${p.filter((x) => x.has_code).length})` },
    ];
    const wrap = document.getElementById("tier-tabs");
    wrap.innerHTML = tabs
      .map((t) => `<button type="button" class="filter-tab ${t.id === activeTier ? "active" : ""}" data-tier="${t.id}">${esc(t.label)}</button>`)
      .join("");
    wrap.querySelectorAll(".filter-tab").forEach((b) => {
      b.addEventListener("click", () => {
        setState({ activeTier: b.dataset.tier, openPaperId: null });
        renderCorpusControls();
        renderCorpusTable();
      });
    });

    const buckets = Array.from(new Set(p.map((x) => x.bucket))).sort();
    const sel = document.getElementById("bucket-filter");
    sel.innerHTML =
      `<option value="ALL">${lang === "en" ? "All fields" : "全部学科领域"}</option>` +
      buckets.map((b) => `<option value="${esc(b)}" ${b === activeBucket ? "selected" : ""}>${esc(b)}</option>`).join("");
  }

  function renderCorpusTable() {
    const { lang, activeTier, activeBucket, searchQuery, openPaperId } = getState();
    const q = searchQuery.trim().toLowerCase();
    const filtered = DATA.papers.filter((x) => {
      if (activeTier === "L3" && x.tier !== "L3") return false;
      if (activeTier === "L2" && x.tier !== "L2") return false;
      if (activeTier === "L1" && x.tier !== "L1") return false;
      if (activeTier === "SUBMITTED" && x.status !== "Submitted") return false;
      if (activeTier === "CODE" && !x.has_code) return false;
      if (activeBucket !== "ALL" && x.bucket !== activeBucket) return false;
      if (q) {
        const hay = `${x.title} ${x.venue} ${x.doi} ${x.domain} ${x.bucket} ${x.id}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    document.getElementById("corpus-count").textContent =
      lang === "en"
        ? `Showing ${filtered.length} of ${DATA.papers.length} published Zenodo preprints · click any row to inspect abstract & compute bill`
        : `显示 ${filtered.length} / ${DATA.papers.length} 篇已发布 Zenodo 预印本 · 点击任意行展开摘要与算力账单`;

    const th =
      lang === "en"
        ? ["Tier", "Title & Target Venue", "Field", "Status", "Zenodo DOI", "Compute"]
        : ["等级", "论文标题与目标期刊", "领域", "状态", "Zenodo DOI", "实测算力"];

    const body = filtered
      .map((x) => {
        const isOpen = x.id === openPaperId;
        const usd = calcUsd(x.uncached_tokens, x.cached_tokens, x.output_tokens, true);
        const stTxt = lang === "en" ? x.status : x.status === "Submitted" ? "已投期刊" : "预印本";
        const row = `
          <tr class="paper-row ${isOpen ? "open" : ""}" data-id="${esc(x.id)}">
            <td><span class="tier-tag ${esc(x.tier)}">${esc(x.tier)}</span></td>
            <td>
              <span class="paper-title">${esc(x.title)}</span>
              <span class="paper-sub">${esc(x.venue)}${x.has_code ? (lang === "en" ? " · Verified code supplement" : " · 含独立验证代码") : ""}</span>
            </td>
            <td style="white-space:nowrap;font-size:0.8rem;color:var(--ink-2)">${esc(x.bucket)}</td>
            <td style="white-space:nowrap"><span class="status-mark ${x.status === "Submitted" ? "sub" : "pre"}">${esc(stTxt)}</span></td>
            <td class="mono" style="white-space:nowrap;font-size:0.78rem">
              <a href="${esc(x.zenodo_url)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">${esc(x.doi.replace("10.5281/", ""))}</a>
            </td>
            <td class="num mono" style="white-space:nowrap;font-size:0.78rem">${x.runs}r · ${x.worker_minutes}m</td>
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
                  ${x.hal_url ? `<a href="${esc(x.hal_url)}" target="_blank" rel="noopener">HAL: ${esc(x.hal_id)}</a>` : ""}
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

    document.getElementById("corpus-table-wrap").innerHTML = `
      <table class="data-table">
        <thead><tr>
          <th>${th[0]}</th><th>${th[1]}</th><th>${th[2]}</th><th>${th[3]}</th><th>${th[4]}</th><th class="num">${th[5]}</th>
        </tr></thead>
        <tbody>${body}</tbody>
      </table>`;

    document.querySelectorAll("tr.paper-row").forEach((tr) => {
      tr.addEventListener("click", () => {
        const id = tr.dataset.id;
        setState({ openPaperId: getState().openPaperId === id ? null : id });
        renderCorpusTable();
      });
    });
  }

  const TIER_LADDER = [
    {
      tier: "L5",
      oa: "7.9 – 15.4",
      count: "0",
      en: {
        def: "Apex of all mathematics (once-in-years breakthroughs)",
        journals: "Annals of Math., Acta Math., JAMS, Inventiones, IHÉS",
        metrics: "Math Top 4/5 · JCR Q1 (Top ~1%) · CAS 1区 Top · MathSciNet MCQ Top 1%",
      },
      zh: {
        def: "全数学最顶尖（数年一遇的突破）",
        journals: "Annals of Math., Acta Math., JAMS, Inventiones, IHÉS",
        metrics: "数学四大/五大 · JCR Q1（前 ~1%）· 中科院数学 1 区 Top · MCQ 前 1%",
      },
    },
    {
      tier: "L4",
      oa: "3.0 – 7.6",
      count: "0",
      en: {
        def: "Top general journals & apex subfield flagships",
        journals: "Duke Math. J., CPAM, JEMS, GAFA, JCTB, Ann. Probab., PTRF, J. ACM",
        metrics: "Math Tier-1 · JCR Q1 (Top ~3–5%) · CAS 1区 Top · CCF-A (J. ACM)",
      },
      zh: {
        def: "顶尖综合刊 / 各方向最高专业顶刊",
        journals: "Duke Math. J., CPAM, JEMS, GAFA, JCTB, Ann. Probab., PTRF, J. ACM",
        metrics: "数学一流/顶刊 · JCR Q1（前 ~3–5%）· 中科院 1 区 Top · CCF-A（J. ACM）",
      },
    },
    {
      tier: "L3",
      oa: "1.7 – 6.0",
      count: `${DATA.overview.l3_zenodo} (3 sub.)`,
      en: {
        def: "Strong general & premier subfield flagships (High Track target)",
        journals: "Adv. Math., Trans. AMS, Math. Ann., JCTA, SINUM, SIMAX, MOR, IEEE TIT, SICOMP, DCG",
        metrics: "Strong Q1 / Subfield Flagship · JCR Q1 (Top ~5–15%) · CAS 1区–2区 Top · CCF-A (IEEE TIT, SICOMP)",
      },
      zh: {
        def: "强综合刊 / 各方向公认一流专业旗舰（冲击档目标）",
        journals: "Adv. Math., Trans. AMS, Math. Ann., JCTA, SINUM, SIMAX, MOR, IEEE TIT, SICOMP, DCG",
        metrics: "强 Q1 / 学科旗舰 · JCR Q1（前 ~5–15%）· 中科院 1 区–2 区 Top · CCF-A（IEEE TIT, SICOMP）",
      },
    },
    {
      tier: "L2",
      oa: "1.0 – 3.4",
      count: `${DATA.overview.l2_zenodo} (7 sub.)`,
      en: {
        def: "Solid mainstream respected specialist journals (Standard Track core)",
        journals: "PAMS, BIT Numer. Math., Eur. J. Combin., E-JC, JTP, LAA, ORL, SIDMA, Algorithmica, DCC",
        metrics: "Mainstream SCI Specialist · JCR Q1–Q2 (Q3 in low-IF pure math) · CAS 2区–3区 · CCF-B",
      },
      zh: {
        def: "各方向主流、受尊重的专业刊（标准档主力）",
        journals: "PAMS, BIT Numer. Math., Eur. J. Combin., E-JC, JTP, LAA, ORL, SIDMA, Algorithmica, DCC",
        metrics: "扎实 SCI 专业刊 · JCR Q1–Q2（部分低引纯数 Q3）· 中科院 2 区–3 区 · CCF-B",
      },
    },
    {
      tier: "L1",
      oa: "0.6 – 3.0",
      count: `${DATA.overview.l1_zenodo} (1 sub.)`,
      en: {
        def: "Reputable broad-scope specialist & short-note journals",
        journals: "Discrete Math., Stat. Probab. Lett., JMAA, TCS, JCAM, Appl. Math. Lett., Arch. Math.",
        metrics: "Reputable SCI/SCIE · JCR Q2–Q3 (Q1 in applied niches like JCAM/AML) · CAS 3区–4区 · CCF-B/C",
      },
      zh: {
        def: "有声誉、接收面较宽的正规专业刊 / 短文刊",
        journals: "Discrete Math., Stat. Probab. Lett., JMAA, TCS, JCAM, Appl. Math. Lett., Arch. Math.",
        metrics: "正规 SCI/SCIE · JCR Q2–Q3（数值应用类可达 Q1）· 中科院 3 区–4 区 · CCF-B/C",
      },
    },
    {
      tier: "L0",
      oa: "varies",
      count: "0",
      en: {
        def: "Other legitimate peer-reviewed non-predatory journals",
        journals: "Unlisted peer-reviewed journals (predatory / pay-to-publish strictly banned)",
        metrics: "SCIE / ESCI / Scopus / MathSciNet peer-reviewed baseline",
      },
      zh: {
        def: "其他正规同行评审期刊（严格禁投掠夺性/收费即发刊物）",
        journals: "表外非掠夺性正规同行评审期刊",
        metrics: "SCIE / ESCI / Scopus / MathSciNet 同行评审底线",
      },
    },
  ];

  function renderTierLadder() {
    const { lang } = getState();
    const th =
      lang === "en"
        ? ["Tier", "Definition & Representative Journals", "Common Academic Metrics (Approx.)", "OpenAlex 2yr", "Corpus"]
        : ["等级", "定位与代表性期刊", "常见学术指标大致对应", "OpenAlex 2年均引", "本库已发"];
    document.getElementById("tier-ladder-wrap").innerHTML = `
      <table class="data-table">
        <thead><tr>
          <th>${th[0]}</th><th>${th[1]}</th><th>${th[2]}</th><th class="num">${th[3]}</th><th class="num">${th[4]}</th>
        </tr></thead>
        <tbody>
          ${TIER_LADDER.map((row) => {
            const t = row[lang];
            const tagCls = row.tier === "L3" || row.tier === "L2" || row.tier === "L1" ? row.tier : "";
            return `<tr>
              <td><span class="tier-tag ${tagCls}">${row.tier}</span></td>
              <td>
                <span class="paper-title" style="font-size:0.95rem">${esc(t.def)}</span>
                <span class="paper-sub">${esc(t.journals)}</span>
              </td>
              <td style="font-size:0.83rem;color:var(--ink-2)">${esc(t.metrics)}</td>
              <td class="num mono" style="white-space:nowrap;font-size:0.8rem">${esc(row.oa)}</td>
              <td class="num mono" style="white-space:nowrap;font-size:0.8rem;${row.tier === "L3" ? "color:var(--accent);font-weight:600" : ""}">${esc(row.count)}</td>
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

  function renderAll() {
    applyI18n();
    renderHeroLedger();
    renderGates();
    renderFunnel();
    renderDailyChart();
    renderRoleChart();
    renderUnitTable();
    renderRoleTable();
    renderTierLadder();
    renderCorpusControls();
    renderCorpusTable();
    renderInvariants();
  }

  document.getElementById("lang-toggle").addEventListener("click", () => {
    setState({ lang: getState().lang === "en" ? "zh" : "en" });
    renderAll();
  });
  ["rate-uncached", "rate-cached", "rate-output"].forEach((id) => {
    document.getElementById(id).addEventListener("input", () => {
      renderUnitTable();
      renderRoleTable();
      renderCorpusTable();
    });
  });
  document.getElementById("bucket-filter").addEventListener("change", (e) => {
    setState({ activeBucket: e.target.value, openPaperId: null });
    renderCorpusTable();
  });
  document.getElementById("search-input").addEventListener("input", (e) => {
    setState({ searchQuery: e.target.value, openPaperId: null });
    renderCorpusTable();
  });

  renderAll();
})();
