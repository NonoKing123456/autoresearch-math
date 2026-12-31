(() => {
  const DATA = window.AUTORESEARCH_DATA;
  if (!DATA) return;
  const OV = DATA.overview;
  const UE = DATA.unit_economics;
  const PAPERS = DATA.papers;
  const PAGE = 8;

  // Typical frontier API pricing, $ per 1M tokens: uncached input / cached input / output.
  const RATE = { u: 2.5, c: 0.25, o: 15 };
  const usd = (u, c, o) => (u * RATE.u + c * RATE.c + o * RATE.o) / 1e6;
  const paperUsd = (p) => usd(p.uncached_tokens, p.cached_tokens, p.output_tokens);
  const costStd = usd(UE.standard.median_uncached, UE.standard.median_cached, UE.standard.median_output);
  const costHigh = usd(UE.high.median_uncached, UE.high.median_cached, UE.high.median_output);
  const hrs = (min, isZh) => {
    if (min == null) return "";
    if (isZh) return min >= 60 ? (min / 60).toFixed(1) + " 小时" : Math.round(min) + " 分钟";
    return min >= 60 ? (min / 60).toFixed(1) + " h" : Math.round(min) + " min";
  };
  const pl = (n, s, p) => `${n} ${n === 1 ? s : p || s + "s"}`;

  const ROLE_LABELS = {
    en: {
      scout_high: "Literature triage & scoping",
      speedtest: "1-hour feasibility check",
      prove: "Proof derivation",
      weigh: "Result weight assessment",
      verify: "Independent code verification",
      redteam: "Cold red-team #1",
      redteam2: "Cross-model red-team #2",
      calibrate: "Journal benchmark calibration",
      referee: "Pre-draft mock referee",
      draft: "LaTeX manuscript drafting",
      referee_draft: "Post-draft mock referee",
    },
    zh: {
      scout_high: "高阶选题与文献查重",
      speedtest: "1 小时可行性速测",
      prove: "核心证明推导",
      weigh: "分量评估",
      verify: "独立代码验算",
      redteam: "冷红队一审",
      redteam2: "异构模型冷审二审",
      calibrate: "真论文定级校准",
      referee: "稿前模拟审稿",
      draft: "LaTeX 论文成稿",
      referee_draft: "稿后模拟终审",
    },
  };
  const REF_ZH = {
    ACCEPT: "建议接收",
    MINOR_REVISION: "小修",
    MAJOR_REVISION: "大修（见注）",
    REVISED_AND_SUBMITTED: "修订后已投稿",
  };

  const F = Object.fromEntries(DATA.funnel.map((f) => [f.stage, f.count]));
  const ROLE = Object.fromEntries(DATA.role_stats.map((r) => [r.role, r]));
  const runsOf = (...roles) => roles.reduce((s, r) => s + (ROLE[r] ? ROLE[r].runs : 0), 0);
  const nSub = PAPERS.filter((p) => p.status === "Submitted").length;
  const nDoi = PAPERS.filter((p) => p.doi).length;
  const nVenues = new Set(PAPERS.map((p) => p.venue)).size;
  const tierCount = (t) => PAPERS.filter((p) => p.tier === t).length;
  const totalScripts = OV.total_verify_scripts || PAPERS.reduce((s, p) => s + (p.audit_stats ? p.audit_stats.scripts : 0), 0);

  // Top 2 Hero Spotlight breakthroughs (Dual-L4 Top-Tier Sprint -> Advances in Mathematics)
  const FEATURED_HERO = [
    {
      id: "harary-kainen-schwenk-toroidal-grid-crossing",
      badge_en: "L4 · TOP-TIER SPRINT · ACCEPT",
      badge_zh: "L4 · 高刊冲刺 · 审稿建议接收",
      en: "Resolves the 1973 Harary–Kainen–Schwenk conjecture: proves the crossing number of every toroidal grid $C_m \\times C_n$ ($3 \\le m \\le n$) is exactly $(m-2)n$.",
      zh: "解决 1973 年 Harary–Kainen–Schwenk 公开猜想：证明任意环面网格图 $C_m \\times C_n$（$3 \\le m \\le n$）的平面交叉数精确等于 $(m-2)n$。",
    },
    {
      id: "wielandt-homogeneous-injectivity-extremum",
      badge_en: "L4 · TOP-TIER SPRINT",
      badge_zh: "L4 · 高刊冲刺",
      en: "Proves the sharp homogeneous Wielandt injectivity exponent $D^2 - D + 1$ for complex $D \\times D$ matrix spaces (normal MPS bond-dimension bound) and classifies its extremizers.",
      zh: "证明复 $D \\times D$ 矩阵空间齐次 Wielandt 单射指数（正规矩阵乘积态键维上界）的精确极值 $D^2 - D + 1$，并刻画其全部极值结构。",
    },
  ];

  // Next 4 Flagship Breakthroughs across PDE, 3D Probability, Graph Theory & Functional Analysis
  const FEATURED = [
    {
      id: "saint-venant-sharp-planar-asymptotics",
      badge_en: "L4 · CPAM · ACCEPT",
      badge_zh: "L4 · CPAM · 审稿建议接收",
      en: "Determines the sharp asymptotic quadratic constant $\\pi^2 / (4\\pi + 8\\log 2 - \\pi^2)$ in the planar Saint-Venant torsional rigidity inequality near the disk—strictly below the ellipse value $\\pi^2/8$.",
      zh: "精确求出平面 Saint-Venant 扭转刚度不等式在圆盘邻域的最优二次稳定系数 $\\pi^2 / (4\\pi + 8\\log 2 - \\pi^2)$，严格小于椭圆值 $\\pi^2/8$。",
    },
    {
      id: "paper-cubic-saw-power-saving-dda6678ea5cc",
      badge_en: "L4 · PTRF",
      badge_zh: "L4 · PTRF",
      en: "Proves polynomial decay $O(N^{-\\kappa})$ ($\\kappa = 10^{-6}$) for the length-averaged critical self-avoiding bridge mass $b_j \\mu^{-j}$ on the 3D cubic lattice.",
      zh: "证明三维立方格临界自回避桥（SAW bridges）平均质量 $b_j \\mu^{-j}$ 满足多项式衰减 $O(N^{-\\kappa})$（$\\kappa = 10^{-6}$）。",
    },
    {
      id: "matthews-sumner-claw-free-hamiltonicity",
      badge_en: "L3 CALIBRATED · AUDIT B: L4",
      badge_zh: "L3 校准 · 独立盲审 B 评 L4",
      en: "Establishes Catlin's Conjecture 4: proves the Petersen graph is the unique connected reduced graph of minimum degree $\\ge 3$ and two-tree shortfall $3$, certified across all $153{,}090$ finite cases.",
      zh: "无限制证明 Catlin 猜想 4（Petersen 图是最小度 $\\ge 3$ 且双树短缺度为 $3$ 的唯一连通约化图），全部 $153{,}090$ 个有限情形经独立代码复现验证。",
    },
    {
      id: "schatten-hlawka-sharp-defects",
      badge_en: "L3 CALIBRATED · AUDIT B: L4",
      badge_zh: "L3 校准 · 独立盲审 B 评 L4",
      en: "Determines the exact large-$p$ Schatten-norm Hlawka constant $C_p^{[2]}$ for complex two-column matrices to all orders, classifies all extremizers, and proves the sharp stability spectrum.",
      zh: "精确确定大 $p$ 情形复双列矩阵 Schatten 范数 Hlawka 不等式的最优常数 $C_p^{[2]}$ 及其全阶展开，完整刻画极值阵并给出尖锐稳定谱。",
    },
  ];

  const EXTRA_FLAGSHIPS = [
    { id: "torus-nearest-neighbor-coalescent-above-six", en: "Torus Coalescent Scaling d>6 (L4 · PTRF)", zh: "高维环面渗流凝聚极限（L4 · PTRF）" },
    { id: "alternating-ising-cutoff-profile", en: "Ising Cutoff Profile (L4 · Ann. Probab.)", zh: "Ising 环交替初态截断轮廓（L4 · Ann. Probab.）" },
    { id: "elephant-walk-critical-excursion-window", en: "Elephant Random Walk (L4 · Ann. Probab.)", zh: "临界窗口大象随机游走（L4 · Ann. Probab.）" },
    { id: "subcritical-parking-survival-covariance", en: "Parking Survival Covariance (L4 · PTRF)", zh: "直线停车空间协方差（L4 · PTRF）" },
    { id: "five-leaf-inducibility-infinite-spine", en: "Five-Leaf Tree Inducibility (L4 · JCTB)", zh: "五叶二叉树精确诱导率（L4 · JCTB）" },
    { id: "peres-stationary-planar-poisson-matching", en: "Planar Poisson Matching (L3 · AAP / Audit B: L4)", zh: "平面平稳 Poisson 匹配（L3 · AAP / 盲审 B 评 L4）" },
    { id: "weighted-rademacher-spectral-norm", en: "Weighted Rademacher Norm (Submitted · Trans. AMS)", zh: "加权 Rademacher 谱范数（已投 Trans. AMS）" },
    { id: "uniform-auction-lottery-optimality", en: "Uniform Auction Optimality (Submitted · MOR)", zh: "均匀估值拍卖收益最优（已投 MOR）" },
    { id: "small-smoothness-cubature", en: "Small-Smoothness Cubature (Submitted · SINUM)", zh: "小混合光滑度数值积分（已投 SINUM）" },
  ];

  const T = {
    en: {
      page_title: "AutoResearch — Yiheng Fang",
      search_aria: "Search papers",
      nav_results: "Results",
      nav_how: "How it works",
      cta_papers: "Browse the papers",
      cta_code: "Read the code",
      field_label: "Field",
      cut: (n) =>
        OV.audit_bounced_projects
          ? `${n} permanently killed here; ${OV.audit_bounced_projects} initial proofs bounced back for mandatory repair (${OV.audit_revise_events} REVISE verdicts)`
          : `${n} proofs that looked finished were stopped here`,
      nav_papers: "Papers",
      title: "Can AI models do research mathematics that holds up?",
      lede: "I built a pipeline to find out. Models propose and prove results; independent code and a second model try to break every proof before anything gets written up.",
      stats: [
        [PAPERS.length, `preprints (${nDoi} live Zenodo DOIs)`],
        [tierCount("L4"), `L4 top-tier breakthroughs · ${tierCount("L3")} L3`],
        [OV.audit_revise_events || 360, `cold-audit REVISE bounces (${OV.audit_bounced_projects || 172} drafts repaired · ${F["G1 Proved"] - F["G2 Verified & Red-Teamed"]} killed)`],
        [totalScripts, `runnable verify scripts across ${PAPERS.length} dossiers`],
      ],
      ribbon: [
        ["crimson", OV.audit_revise_events || 360, "Cold-audit REVISE bounces", `${OV.audit_bounced_projects || 172} initial proofs forced back to repair`],
        ["amber", F["G1 Proved"] - F["G2 Verified & Red-Teamed"], "Proofs permanently killed", "Eliminated at Gate 2 — never drafted"],
        ["", OV.referee_major_revisions || 48, "Drafts sent to major revision", "Intercepted by post-LaTeX mock referees"],
        ["slate", OV.narrowed_projects || 18, "Honest scope narrowings", "Downgraded when full conjecture stalled"],
      ],
      step_kpis: {
        1: `<b>${OV.narrowed_projects || 18}</b> honest scope narrowings · no bluffing`,
        2: `<b>${OV.audit_revise_events || 360}</b> REVISE bounces (<b>${OV.audit_bounced_projects || 172}</b> drafts) · <b>${F["G1 Proved"] - F["G2 Verified & Red-Teamed"]}</b> killed`,
        4: `<b>${OV.referee_major_revisions || 48}</b> post-draft major revisions caught`,
      },
      feat_title: "Flagship breakthroughs",
      feat_note: "Headline L4 and Top-Tier Sprint results—each backed by dual-model isolated cold audits, prior-work checks, and runnable verification code.",
      feat_more_lbl: "More L4 & under-review highlights:",
      view_all_l4: "Filter all L4 papers →",
      submitted_to: "Submitted to",
      target: "Target:",
      work: (p) =>
        p.wave === 2
          ? `${p.runs ? p.runs + " runs · " + hrs(p.worker_minutes, false) + " · " : ""}${pl(p.audit_stats ? p.audit_stats.redteams : 2, "cold audit")} · ${pl(p.audit_stats ? p.audit_stats.scripts : 0, "verify script")}`
          : `${p.runs} model runs · ${hrs(p.worker_minutes, false)} · about $${paperUsd(p).toFixed(0)}`,
      how_title: "How it works",
      how_note: `Each step has to pass before the next one starts. The bars show how many of all ${OV.total_projects} attempted problems got through.`,
      steps: [
        ["Pick an open problem", "Search the literature first, so nothing already known — or a quick corollary of something known — gets proved again.", F["G0 Registered"], runsOf("scout_high", "speedtest")],
        ["Prove & self-test", `Derive the proof and verify finite cases in code; when a full conjecture stalls, honestly narrow scope (${OV.narrowed_projects || 18} cases) or abort rather than bluff.`, F["G1 Proved"], runsOf("prove", "weigh")],
        ["Try to break it", `Separate code recomputes finite checks from scratch, while isolated cold auditors hunt for logical holes and prior-work collisions.`, F["G2 Verified & Red-Teamed"], runsOf("verify", "redteam", "redteam2")],
        ["Choose the journal honestly", "Compare the result with at least five recent papers from the target journal, then have a mock referee read it as that journal would.", F["G3 Venue Calibrated"], runsOf("calibrate", "referee")],
        ["Draft, referee & archive", `Only now is LaTeX written. A cold mock referee audits the compiled draft (${OV.referee_major_revisions || 46} major-revision bounces), shipping each paper with a 20-min check guide & open dossier.`, F["G4 Drafted & Bundled"], runsOf("draft", "referee_draft")],
      ],
      passed: "passed",
      runs_lbl: "runs",
      after_steps: `Across all ${OV.total_projects} attempted problems (${OV.calendar_start} – ${OV.calendar_end}), <b>${F["G4 Drafted & Bundled"]}</b> manuscripts passed every gate; <b>${PAPERS.length}</b> unique preprints (<b>${tierCount("L4")} L4 · ${tierCount("L3")} L3 · ${tierCount("L2")} L2 · ${tierCount("L1")} L1</b>) are openly indexed here with public audit dossiers, and <b>${nSub}</b> went to distinct journals.`,
      papers_title: "Papers",
      search: "Search",
      spread: `Tier is the level of the calibrated journal: L4 apex flagship, L3 subfield flagship, L2 solid specialist, L1 broad-scope. ${nVenues} journals in all.`,
      chips: { ALL: "All", L4: "L4", L3: "L3", L2: "L2", L1: "L1", SUB: "Submitted", CODE: "With code" },
      all_fields: "All fields",
      more: (n) => `Show all ${n}`,
      less: "Show fewer",
      empty: "No papers match.",
      facts: (p) =>
        p.wave === 2
          ? `${p.runs ? p.runs + " model runs · " + hrs(p.worker_minutes, false) + " · " : ""}${p.track === "toptier" ? "Top-Tier Sprint" : "AutoResearch-Slim"} · ${pl(p.bib_count, "reference")} · ${p.published_date}${p.doi ? " · DOI " + p.doi : " · Zenodo upload queued"}`
          : `${p.runs} model runs · ${hrs(p.worker_minutes, false)} of compute · about $${paperUsd(p).toFixed(2)} · ${pl(p.bib_count, "reference")}${p.msc ? " · MSC " + p.msc : ""}`,
      paper_page: "Paper page & BibTeX",
      audit_dossier: "Audit dossier & code",
      zenodo_queued: "Zenodo (uploading…)",
      right_doi: "DOI ✓",
      right_queued: "Queued",
      audit_line: (a) => {
        const parts = [pl(a.redteams, "cold audit")];
        if (a.reductions > 0) parts.push(`${pl(a.reductions, "prior-work / reduction check")}`);
        parts.push(pl(a.scripts, "runnable script"));
        if (a.referee) parts.push(`Referee: ${a.referee.replace(/_/g, " ")}`);
        return `Audit record: ${parts.join(" · ")}`;
      },
      copy: "Copy citation",
      copied: "Copied",
      cost_title: "What it took",
      cost_body: `Everything above (${OV.calendar_start} – ${OV.calendar_end}, ${OV.total_projects} problems attempted) ran in <b>${OV.calendar_days} active days</b>: <b>${OV.total_worker_runs.toLocaleString("en-US")}</b> total model runs (${(OV.core_role_runs || OV.total_worker_runs).toLocaleString("en-US")} core pipeline runs itemized below), about <b>${Math.round(OV.total_worker_hours)} worker-hours</b>, up to <b>${OV.max_parallel_workers}</b> workers in parallel. In the token-metered cohort, a standard paper costs about <b>$${costStd.toFixed(0)}</b> and a hard one about <b>$${costHigh.toFixed(0)}</b> (medians at frontier API prices).`,
      daily_cap: "Model runs per active day",
      cost_more: `Per-role numbers (${(OV.core_role_runs || OV.total_worker_runs).toLocaleString("en-US")} core runs)`,
      th: ["Role", "Runs", "Success", "Avg. min", "Total hrs"],
      foot_author: "Yiheng Fang · New York University",
      foot_code: "Code (MIT)",
      foot_ai: "Every paper here was produced with AI assistance and documented transparently. Machine-readable list for other pipelines:",
      lang_btn: "中文",
    },
    zh: {
      page_title: "AutoResearch — 方奕恒（纽约大学）",
      search_aria: "搜索论文",
      nav_results: "成果",
      nav_how: "工作方式",
      cta_papers: "浏览论文",
      cta_code: "查看代码",
      field_label: "领域",
      cut: (n) =>
        OV.audit_bounced_projects
          ? `${n} 篇在此彻底淘汰；另有 ${OV.audit_bounced_projects} 篇初稿被冷审打回返工（累计 ${OV.audit_revise_events} 次 REVISE）`
          : `${n} 个看似完成的证明在这里被拦下`,
      nav_papers: "论文",
      title: "AI 能做出站得住脚的数学研究吗？",
      lede: "我搭了一套流程来验证这件事：模型负责提出并证明结果；在动笔写论文之前，独立代码和另一个模型会想尽办法推翻每一个证明。",
      stats: [
        [PAPERS.length, `篇公开预印本（${nDoi} 篇已有 Zenodo DOI）`],
        [tierCount("L4"), `篇 L4 顶刊级突破 · ${tierCount("L3")} 篇 L3`],
        [OV.audit_revise_events || 360, `次独立冷审 REVISE 打回（${OV.audit_bounced_projects || 172} 篇初稿返工 · ${F["G1 Proved"] - F["G2 Verified & Red-Teamed"]} 篇彻底淘汰）`],
        [totalScripts, `份可运行验算脚本（覆盖全部 ${PAPERS.length} 份审验档案）`],
      ],
      ribbon: [
        ["crimson", OV.audit_revise_events || 360, "次冷审 REVISE 打回", `${OV.audit_bounced_projects || 172} 篇初稿被当场拦回修补`],
        ["amber", F["G1 Proved"] - F["G2 Verified & Red-Teamed"], "篇证明彻底淘汰", "止步第二关 · 永不进入成稿阶段"],
        ["", OV.referee_major_revisions || 48, "次成稿退回大修", "LaTeX 稿后独立模拟盲审拦截"],
        ["slate", OV.narrowed_projects || 18, "题主动诚实收窄", "攻不下原猜想即降级 · 绝不硬编"],
      ],
      step_kpis: {
        1: `<b>${OV.narrowed_projects || 18}</b> 题诚实收窄 · 绝不硬编送审`,
        2: `<b>${OV.audit_revise_events || 360}</b> 次 REVISE 打回（<b>${OV.audit_bounced_projects || 172}</b> 篇返工）· <b>${F["G1 Proved"] - F["G2 Verified & Red-Teamed"]}</b> 篇淘汰`,
        4: `<b>${OV.referee_major_revisions || 48}</b> 次稿后盲审大修拦截`,
      },
      feat_title: "重磅核心成果",
      feat_note: "最重量级的 L4 与高刊冲刺代表作——每篇均附独立双模型冷审记录、先例核查清单与可运行验算代码。",
      feat_more_lbl: "更多 L4 与在审代表作：",
      view_all_l4: "筛选全部 L4 论文 →",
      submitted_to: "已投",
      target: "目标期刊：",
      work: (p) =>
        p.wave === 2
          ? `${p.runs ? p.runs + " 次调用 · " + hrs(p.worker_minutes, true) + " · " : ""}${p.audit_stats ? p.audit_stats.redteams : 2} 轮冷审 · ${p.audit_stats ? p.audit_stats.scripts : 0} 份验算脚本`
          : `${p.runs} 次模型调用 · ${hrs(p.worker_minutes, true)} · 约 $${paperUsd(p).toFixed(0)}`,
      how_title: "工作方式",
      how_note: `每一步通过了才能进下一步。进度条实时统计全部 ${OV.total_projects} 个立项问题通过各关的数量。`,
      steps: [
        ["选一个公开问题", "先查文献，确认没人解决过，也不是已知结果的简单推论。", F["G0 Registered"], runsOf("scout_high", "speedtest")],
        ["证明与代码自查", `模型推导证明并编写脚本验证有限情形；完整猜想攻不下时须诚实收窄命题（${OV.narrowed_projects || 18} 题）或主动止损，绝不强行编造送审。`, F["G1 Proved"], runsOf("prove", "weigh")],
        ["想办法推翻它", `另写独立代码从头重算有限验证；不共享上下文的异构冷审模型专门找逻辑漏洞与文献撞车。`, F["G2 Verified & Red-Teamed"], runsOf("verify", "redteam", "redteam2")],
        ["老实选期刊", "先和目标期刊近期至少五篇论文逐篇比较，再让模拟审稿人按该刊标准审一遍。", F["G3 Venue Calibrated"], runsOf("calibrate", "referee")],
        ["成稿、盲审与公开建档", `到这一步才写 LaTeX。独立模拟审稿人逐行盲审成稿（累计打回 ${OV.referee_major_revisions || 46} 次大修），每篇附 20 分钟人工核查指南与公开审验档案。`, F["G4 Drafted & Bundled"], runsOf("draft", "referee_draft")],
      ],
      passed: "通过",
      runs_lbl: "次调用",
      after_steps: `累计攻关 <b>${OV.total_projects}</b> 个公开问题（${OV.calendar_start} 至 ${OV.calendar_end}），共 <b>${F["G4 Drafted & Bundled"]}</b> 篇通过全套门控成稿；现公开 <b>${PAPERS.length}</b> 篇去重预印本（<b>${tierCount("L4")} 篇 L4 · ${tierCount("L3")} 篇 L3 · ${tierCount("L2")} 篇 L2 · ${tierCount("L1")} 篇 L1</b>），全部配齐可复现审验档案与代码，其中 <b>${nSub}</b> 篇已投给不同期刊。`,
      papers_title: "论文",
      search: "搜索",
      spread: `等级指目标期刊档次：L4 顶级综合/方向顶刊，L3 方向旗舰刊，L2 扎实专业刊，L1 综合刊。共涉及 ${nVenues} 本期刊。`,
      chips: { ALL: "全部", L4: "L4", L3: "L3", L2: "L2", L1: "L1", SUB: "已投稿", CODE: "含代码" },
      all_fields: "全部领域",
      more: (n) => `显示全部 ${n} 篇`,
      less: "收起",
      empty: "没有匹配的论文。",
      facts: (p) =>
        p.wave === 2
          ? `${p.runs ? p.runs + " 次模型调用 · 算力 " + hrs(p.worker_minutes, true) + " · " : ""}${p.track === "toptier" ? "高刊冲刺线" : "Slim 精简线"} · ${p.bib_count} 篇参考文献 · ${p.published_date}${p.doi ? " · DOI " + p.doi : " · Zenodo 自动挂载排队中"}`
          : `${p.runs} 次模型调用 · 算力 ${hrs(p.worker_minutes, true)} · 约 $${paperUsd(p).toFixed(2)} · ${p.bib_count} 篇参考文献${p.msc ? " · MSC " + p.msc : ""}`,
      paper_page: "论文页与 BibTeX",
      audit_dossier: "审验档案与代码",
      zenodo_queued: "Zenodo（自动上传中…）",
      right_doi: "已获 DOI",
      right_queued: "排队上传",
      audit_line: (a) => {
        const parts = [`${a.redteams} 轮独立冷审`];
        if (a.reductions > 0) parts.push(`核查 ${a.reductions} 项先例与归约`);
        parts.push(`${a.scripts} 份可运行验算脚本`);
        if (a.referee) parts.push(`模拟审稿：${REF_ZH[a.referee] || a.referee}`);
        return `实证审验：${parts.join(" · ")}`;
      },
      copy: "复制引用",
      copied: "已复制",
      cost_title: "算力与吞吐账单",
      cost_body: `全站累计（${OV.calendar_start} 至 ${OV.calendar_end}，立项 ${OV.total_projects} 题 → 公开 ${PAPERS.length} 篇预印本）共耗时 <b>${OV.calendar_days} 个活跃日</b>：累计 <b>${OV.total_worker_runs.toLocaleString("en-US")}</b> 次模型调用（含下表 ${(OV.core_role_runs || OV.total_worker_runs).toLocaleString("en-US")} 次主流程调用），约 <b>${Math.round(OV.total_worker_hours)} 机时</b>，最高 <b>${OV.max_parallel_workers} 路并行</b>。按 Token 计量批次的前沿 API 费率折算，一篇标准论文约 <b>$${costStd.toFixed(0)}</b>，一篇高难冲击论文约 <b>$${costHigh.toFixed(0)}</b>（中位数）。`,
      daily_cap: "各活跃日模型调用次数",
      cost_more: `各角色明细（${(OV.core_role_runs || OV.total_worker_runs).toLocaleString("en-US")} 次主流程调用）`,
      th: ["角色", "调用", "成功率", "平均分钟", "总机时"],
      foot_author: "方奕恒（Yiheng Fang）· 纽约大学（New York University）",
      foot_code: "代码（MIT）",
      foot_ai: "本库论文均在 AI 辅助下完成并透明记录审验过程。供其他流程读取的机器可读列表：",
      lang_btn: "EN",
    },
  };

  const BUCKET_EN = {
    "几何": "Geometry",
    "分析/特殊函数": "Analysis",
    "博弈/社会选择": "Game theory",
    "数值": "Numerical analysis",
    "数论": "Number theory",
    "概率/统计": "Probability",
    "组合/图论": "Combinatorics",
    "编码/设计/有限域": "Coding theory",
    "运筹/优化": "Optimization",
  };
  const TIER_RANK = { L4: 4, L3: 3, L2: 2, L1: 1, L0: 0 };

  const esc = (s) =>
    String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

  let lang = "en";
  try { if (localStorage.getItem("ar-lang") === "zh") lang = "zh"; } catch (_) {}
  let filter = "ALL";
  let field = "ALL";
  let query = "";
  let showAll = false;
  let openId = null;

  const $ = (id) => document.getElementById(id);
  const t = () => T[lang];
  const fieldName = (p) => (lang === "en" ? BUCKET_EN[p.bucket] || p.domain : p.bucket);
  const venueLine = (p, L) =>
    p.status === "Submitted"
      ? `<span class="sub">${esc(L.submitted_to)} ${esc(p.venue)}</span>`
      : `${esc(L.target)} ${esc(p.venue)}`;

  function typeset(el) {
    if (!el || typeof window.renderMathInElement !== "function") return;
    try {
      window.renderMathInElement(el, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "\\[", right: "\\]", display: true },
          { left: "$", right: "$", display: false },
          { left: "\\(", right: "\\)", display: false },
        ],
        macros: {
          "\\E": "\\mathbb{E}", "\\P": "\\mathbb{P}", "\\Pp": "\\mathbb{P}",
          "\\PP": "\\mathbb{P}", "\\Prob": "\\mathbb{P}",
          "\\R": "\\mathbb{R}", "\\RR": "\\mathbb{R}", "\\N": "\\mathbb{N}", "\\Z": "\\mathbb{Z}",
          "\\C": "\\mathbb{C}", "\\CC": "\\mathbb{C}", "\\F": "\\mathbb{F}",
          "\\eps": "\\varepsilon", "\\sech": "\\operatorname{sech}",
          "\\Var": "\\operatorname{Var}", "\\Cov": "\\operatorname{Cov}",
          "\\vol": "\\operatorname{vol}", "\\Pois": "\\operatorname{Pois}", "\\ex": "\\operatorname{ex}",
          "\\dd": "\\mathrm{d}", "\\trans": "^{\\mathsf{T}}", "\\AEY": "\\mathrm{AEY}",
          "\\fl": "\\lfloor #1 \\rfloor", "\\ceil": "\\lceil #1 \\rceil", "\\norm": "\\lVert #1 \\rVert",
        },
        throwOnError: false,
      });
    } catch (_) {}
  }

  function renderStatic() {
    const L = t();
    document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
    document.title = L.page_title;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const v = L[el.dataset.i18n];
      if (typeof v === "string") el.textContent = v;
    });
    $("lang").textContent = L.lang_btn;
    $("q").placeholder = L.search;
    $("q").setAttribute("aria-label", L.search_aria);
    $("cost-body").innerHTML = L.cost_body;
    $("after-steps").innerHTML = L.after_steps;

    $("stats").innerHTML = L.stats.map(([n, s]) => `<li><b>${n}</b><span>${esc(s)}</span></li>`).join("");

    // featured hero + flagship grid
    const renderFeatCard = (f, isHero) => {
      const p = PAPERS.find((x) => x.id === f.id);
      if (!p) return "";
      const badge = lang === "zh" ? f.badge_zh : f.badge_en;
      const zLink = p.zenodo_url
        ? `<a href="${esc(p.zenodo_url)}" target="_blank" rel="noopener">Zenodo (${esc(p.doi)})</a>`
        : `<span class="feat-work">${esc(L.zenodo_queued)}</span>`;
      return `<article class="feat ${isHero ? "hero-card" : ""}">
          <div class="feat-tags">
            <span class="tag ${esc(p.tier)}">${esc(badge)}</span>
            <span class="tag plain">${esc(fieldName(p))}</span>
          </div>
          <p class="feat-claim">${esc(f[lang])}</p>
          <a class="feat-title" href="papers/${esc(p.id)}.html">${esc(p.title)}</a>
          <div class="feat-foot">
            <div>${venueLine(p, L)} · <span class="feat-work">${esc(L.work(p))}</span></div>
            <div class="feat-links">
              ${zLink}
              <a href="papers/${esc(p.id)}.html#audit-dossier">${esc(L.audit_dossier)}</a>
            </div>
          </div>
        </article>`;
    };
    $("featured-hero").innerHTML = FEATURED_HERO.map((f) => renderFeatCard(f, true)).join("");
    $("featured").innerHTML = FEATURED.map((f) => renderFeatCard(f, false)).join("");
    $("feat-more-bar").innerHTML =
      `<div><strong>${esc(L.feat_more_lbl)}</strong> <span class="feat-more-links">${EXTRA_FLAGSHIPS.map(
        (x) => `<a href="papers/${esc(x.id)}.html">${esc(x[lang])}</a>`
      ).join(" · ")}</span></div>` +
      `<button type="button" class="chip on" id="jump-l4">${esc(L.view_all_l4)}</button>`;
    const jumpL4 = $("jump-l4");
    if (jumpL4) {
      jumpL4.addEventListener("click", () => {
        filter = "L4";
        field = "ALL";
        query = "";
        openId = null;
        $("q").value = "";
        showAll = false;
        renderChips();
        renderList();
        $("papers").scrollIntoView({ behavior: "smooth" });
      });
    }
    typeset($("featured-hero"));
    typeset($("featured"));

    // adversarial audit scoreboard ribbon
    const ribbonEl = $("audit-ribbon");
    if (ribbonEl && L.ribbon) {
      ribbonEl.innerHTML = L.ribbon
        .map(
          ([tone, num, lbl, sub]) =>
            `<div class="audit-cell ${esc(tone)}">` +
            `<span class="audit-cell-num">${Number(num).toLocaleString("en-US")}</span>` +
            `<span class="audit-cell-lbl">${esc(lbl)}</span>` +
            `<span class="audit-cell-sub">${esc(sub)}</span>` +
            `</div>`
        )
        .join("");
    }

    // steps with pass counts & bold audit KPI callouts
    const max = OV.total_projects;
    $("steps").innerHTML = L.steps
      .map(
        ([h, p, n, r], i) => {
          const prev = i ? L.steps[i - 1][2] : max;
          const cut = i === 2 && prev > n;
          const kpi = L.step_kpis && L.step_kpis[i];
          return `<li class="step ${cut ? "cut" : ""}">
          <span class="step-n">${i + 1}</span>
          <strong>${esc(h)}</strong><p>${esc(p)}</p>
          ${kpi ? `<div class="step-kpi">${kpi}</div>` : ""}
          <div class="pass">
            <span class="pass-n"><b>${n}</b>/${max}</span>
            <span class="track"><i style="width:${(n / max) * 100}%"></i></span>
            <span class="pass-r">${r.toLocaleString("en-US")} ${esc(L.runs_lbl)}</span>
          </div>
        </li>`;
        }
      )
      .join("");

    // tier spread bar
    const tiers = ["L4", "L3", "L2", "L1"];
    $("spread").innerHTML =
      `<div class="stack">${tiers
        .map((tr) => `<span class="seg ${tr}" style="flex:${tierCount(tr)}" title="${tr}: ${tierCount(tr)}"></span>`)
        .join("")}</div><div class="legend">${tiers
        .map((tr) => `<span><i class="seg ${tr}"></i>${tr} · ${tierCount(tr)}</span>`)
        .join("")}</div><p class="spread-note">${esc(L.spread)}</p>`;

    // daily runs
    const dmax = Math.max(...DATA.daily_runs.map((d) => d.runs));
    $("daily").innerHTML =
      `<p class="daily-cap">${esc(L.daily_cap)}</p><div class="daily-bars">` +
      DATA.daily_runs
        .map((d) => `<div class="day"><span class="day-n">${d.runs}</span><i style="height:${Math.max(2, (d.runs / dmax) * 140)}px"></i><span class="day-d">${d.date.slice(5)}</span></div>`)
        .join("") +
      `</div>`;

    $("role-table").innerHTML =
      `<div class="tbl-scroll"><table><thead><tr>${L.th.map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>` +
      DATA.role_stats
        .map((r) => `<tr><td>${esc((ROLE_LABELS[lang] && ROLE_LABELS[lang][r.role]) || r.role)}</td><td>${r.runs}</td><td>${r.ok_rate}%</td><td>${r.avg_minutes}</td><td>${r.total_hours}</td></tr>`)
        .join("") +
      `</tbody></table></div>`;
  }

  function renderChips() {
    const L = t();
    const count = {
      ALL: PAPERS.length,
      L4: tierCount("L4"),
      L3: tierCount("L3"),
      L2: tierCount("L2"),
      L1: tierCount("L1"),
      SUB: nSub,
      CODE: PAPERS.filter((p) => p.has_code).length,
    };
    $("chips").innerHTML = Object.keys(L.chips)
      .map((k) => `<button type="button" class="chip ${k === filter ? "on" : ""}" data-k="${k}">${esc(L.chips[k])} ${count[k]}</button>`)
      .join("");
    $("chips").querySelectorAll(".chip").forEach((b) =>
      b.addEventListener("click", () => {
        filter = b.dataset.k;
        openId = null;
        showAll = false;
        renderChips();
        renderList();
      })
    );

    const buckets = {};
    PAPERS.forEach((p) => (buckets[p.bucket] = (buckets[p.bucket] || 0) + 1));
    const order = Object.keys(buckets).sort((a, b) => buckets[b] - buckets[a]);
    $("fields").innerHTML =
      `<button type="button" class="field ${field === "ALL" ? "on" : ""}" data-f="ALL"><span>${esc(L.all_fields)}</span><span></span><span class="cnt">${PAPERS.length}</span></button>` +
      order
        .map((b) => `<button type="button" class="field ${field === b ? "on" : ""}" data-f="${esc(b)}"><span>${esc(lang === "en" ? BUCKET_EN[b] || b : b)}</span><span class="track"><i style="width:${(buckets[b] / buckets[order[0]]) * 100}%"></i></span><span class="cnt">${buckets[b]}</span></button>`)
        .join("");
    $("fields").querySelectorAll(".field").forEach((b) =>
      b.addEventListener("click", () => {
        field = b.dataset.f;
        openId = null;
        showAll = false;
        renderChips();
        renderList();
      })
    );
  }

  function citation(p) {
    if (p.doi) return `Yiheng Fang (${(p.published_date || "2026").slice(0, 4)}). ${p.title}. Zenodo. https://doi.org/${p.doi}`;
    return `Yiheng Fang (${(p.published_date || "2026").slice(0, 4)}). ${p.title}. AutoResearch Open Preprint. https://nonoking123456.github.io/autoresearch-math/papers/${p.id}.html`;
  }

  function renderList() {
    const L = t();
    const q = query.trim().toLowerCase();
    const rows = PAPERS.filter((p) => {
      if (filter === "SUB" && p.status !== "Submitted") return false;
      if (filter === "CODE" && !p.has_code) return false;
      if (["L4", "L3", "L2", "L1"].includes(filter) && p.tier !== filter) return false;
      if (field !== "ALL" && p.bucket !== field) return false;
      if (q && !`${p.title} ${p.venue} ${p.doi || ""} ${p.domain} ${BUCKET_EN[p.bucket] || ""} ${p.bucket} ${(p.keywords || []).join(" ")}`.toLowerCase().includes(q)) return false;
      return true;
    }).sort(
      (a, b) =>
        TIER_RANK[b.tier] - TIER_RANK[a.tier] ||
        (b.track === "toptier") - (a.track === "toptier") ||
        (b.status === "Submitted") - (a.status === "Submitted") ||
        a.title.localeCompare(b.title)
    );

    const limited = !showAll && !q && rows.length > PAGE;
    const shown = limited ? rows.slice(0, PAGE) : rows;

    $("list").innerHTML = shown.length
      ? shown
          .map((p) => {
            const open = p.id === openId;
            const zAnchor = p.zenodo_url
              ? `<a href="${esc(p.zenodo_url)}" target="_blank" rel="noopener">Zenodo</a>`
              : `<span class="p-facts">${esc(L.zenodo_queued)}</span>`;
            const detail = open
              ? `<div class="p-detail">
                  <p>${esc(p.abstract)}</p>
                  ${p.audit_stats ? `<p class="p-facts">${esc(L.audit_line(p.audit_stats))}</p>` : ""}
                  <p class="p-facts">${esc(L.facts(p))}</p>
                  <div class="p-links">
                    ${zAnchor}
                    <a href="papers/${esc(p.id)}.html">${esc(L.paper_page)}</a>
                    <a href="papers/${esc(p.id)}.html#audit-dossier">${esc(L.audit_dossier)}</a>
                    ${p.hal_url ? `<a href="${esc(p.hal_url)}" target="_blank" rel="noopener">HAL</a>` : ""}
                    <button type="button" class="copy" data-cite="${esc(citation(p))}">${esc(L.copy)}</button>
                  </div>
                </div>`
              : "";
            const rightTag = p.wave === 2 ? (p.doi ? L.right_doi : L.right_queued) : hrs(p.worker_minutes, lang === "zh");
            return `<li class="paper">
                <button type="button" class="paper-btn" data-id="${esc(p.id)}" aria-expanded="${open}">
                  <span class="p-title">${esc(p.title)}</span>
                  <span class="tier ${esc(p.tier)}">${esc(p.tier)}</span>
                  <span class="p-meta">${venueLine(p, L)} · ${esc(fieldName(p))}</span>
                  <span class="p-hrs">${esc(rightTag)}</span>
                </button>${detail}
              </li>`;
          })
          .join("")
      : `<li class="empty">${esc(L.empty)}</li>`;

    const more = $("more");
    if (rows.length > PAGE && !q) {
      more.hidden = false;
      more.textContent = showAll ? L.less : L.more(rows.length);
    } else {
      more.hidden = true;
    }

    typeset($("list"));

    $("list").querySelectorAll(".paper-btn").forEach((b) =>
      b.addEventListener("click", () => {
        openId = openId === b.dataset.id ? null : b.dataset.id;
        renderList();
      })
    );
    $("list").querySelectorAll(".copy").forEach((b) =>
      b.addEventListener("click", () => {
        try { navigator.clipboard.writeText(b.dataset.cite); } catch (_) {}
        b.textContent = t().copied;
        setTimeout(() => (b.textContent = t().copy), 1500);
      })
    );
  }

  function renderAll() {
    renderStatic();
    renderChips();
    renderList();
  }

  $("lang").addEventListener("click", () => {
    lang = lang === "en" ? "zh" : "en";
    try { localStorage.setItem("ar-lang", lang); } catch (_) {}
    renderAll();
  });
  $("q").addEventListener("input", (e) => {
    query = e.target.value;
    renderList();
  });
  $("more").addEventListener("click", () => {
    const wasAll = showAll;
    showAll = !showAll;
    renderList();
    if (wasAll) $("papers").scrollIntoView({ behavior: "smooth" });
  });

  renderAll();
  window.addEventListener("load", () => {
    typeset($("featured-hero"));
    typeset($("featured"));
    typeset($("list"));
  });
})();
