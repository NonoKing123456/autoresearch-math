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
  const hrs = (min) => (min >= 60 ? (min / 60).toFixed(1) + " h" : Math.round(min) + " min");

  const F = Object.fromEntries(DATA.funnel.map((f) => [f.stage, f.count]));
  const ROLE = Object.fromEntries(DATA.role_stats.map((r) => [r.role, r]));
  const runsOf = (...roles) => roles.reduce((s, r) => s + (ROLE[r] ? ROLE[r].runs : 0), 0);
  const nSub = PAPERS.filter((p) => p.status === "Submitted").length;
  const nVenues = new Set(PAPERS.map((p) => p.venue)).size;
  const tierCount = (t) => PAPERS.filter((p) => p.tier === t).length;

  // Hand-written one-line summaries of the abstracts, for the featured papers.
  const FEATURED = [
    {
      id: "weighted-rademacher-spectral-norm",
      en: "Proves a conjecture of Latała and Świątkowski: a two-sided formula for the expected spectral norm of any random sign matrix.",
      zh: "证明了 Latała 与 Świątkowski 的一个猜想：给出任意随机符号矩阵谱范数期望的双边估计。",
    },
    {
      id: "uniform-auction-lottery-optimality",
      en: "Shows that a simple deterministic auction earns the most revenue possible — lotteries included — when a buyer values up to 82 goods uniformly at random.",
      zh: "证明当买家对至多 82 件商品的估值均匀随机时，一种简单的确定性拍卖已是收益最优，任何抽奖式机制都无法超过它。",
    },
    {
      id: "small-smoothness-cubature",
      en: "Pins down the optimal error of numerical integration for functions of small mixed smoothness, down to the $\\sqrt{\\log\\log m}$ factor at the boundary case.",
      zh: "确定了小混合光滑度函数数值积分的最优误差阶，连临界情形中的 $\\sqrt{\\log\\log m}$ 因子也精确刻画。",
    },
  ];

  const T = {
    en: {
      nav_results: "Results",
      nav_how: "How it works",
      cta_papers: "Browse the papers",
      cta_code: "Read the code",
      field_label: "Field",
      cut: (n) => `${n} proofs that looked finished were stopped here`,
      nav_papers: "Papers",
      title: "Can AI models do research mathematics that holds up?",
      lede: "I built a pipeline to find out. Models propose and prove results; independent code and a second model try to break every proof before anything gets written up.",
      stats: [
        [PAPERS.length, "preprints on Zenodo"],
        [nSub, "submitted to journals"],
        [OV.total_projects, "problems attempted"],
      ],
      feat_title: "Three results now under review",
      submitted_to: "Submitted to",
      target: "Target:",
      work: (p) => `${p.runs} model runs · ${hrs(p.worker_minutes)} · about $${paperUsd(p).toFixed(0)}`,
      how_title: "How it works",
      how_note: "Each step has to pass before the next one starts. The bars show how many of the 100 problems got through.",
      steps: [
        ["Pick an open problem", "Search the literature first, so nothing already known — or a quick corollary of something known — gets proved again.", F["G0 Registered"], runsOf("scout_high", "speedtest")],
        ["Prove it", "A model writes the proof. Harder problems get several independent attempts.", F["G1 Proved"], runsOf("prove", "weigh")],
        ["Try to break it", `Separate code recomputes every finite check from scratch, and a second model with no shared context looks for a hole.`, F["G2 Verified & Red-Teamed"], runsOf("verify", "redteam", "redteam2")],
        ["Choose the journal honestly", "Compare the result with at least five recent papers from the target journal, then have a mock referee read it as that journal would.", F["G3 Venue Calibrated"], runsOf("calibrate", "referee")],
        ["Write, referee, sign off", "Only now is LaTeX written. The mock referee checks the finished draft, and I go through the key steps before anything is published.", F["G4 Drafted & Bundled"], runsOf("draft", "referee_draft")],
      ],
      passed: "passed",
      runs_lbl: "runs",
      after_steps: `In the end <b>${F["Zenodo Published (DOI)"]}</b> became public preprints and <b>${F["Journal Submitted"]}</b> went to journals — each to a different one.`,
      papers_title: "Papers",
      search: "Search",
      spread: `Tier is the level of the target journal: L3 subfield flagship, L2 solid specialist, L1 broad-scope. ${nVenues} different journals in all.`,
      chips: { ALL: "All", SUB: "Submitted", L3: "L3", L2: "L2", L1: "L1", CODE: "With code" },
      all_fields: "All fields",
      more: (n) => `Show all ${n}`,
      less: "Show fewer",
      empty: "No papers match.",
      facts: (p) => `${p.runs} model runs · ${hrs(p.worker_minutes)} of compute · about $${paperUsd(p).toFixed(2)} · ${p.bib_count} references${p.msc ? " · MSC " + p.msc : ""}`,
      paper_page: "Paper page & BibTeX",
      audit_dossier: "Audit dossier & code",
      audit_line: (a) =>
        `Audit record: ${a.redteams} cold red-team${a.redteams > 1 ? "s" : ""} · ${a.reductions} classical reduction${a.reductions === 1 ? "" : "s"} ruled out · ${a.scripts} runnable script${a.scripts === 1 ? "" : "s"}${a.referee ? " · Referee: " + a.referee : ""}`,
      copy: "Copy citation",
      copied: "Copied",
      has_code: "Includes verification code.",
      cost_title: "What it took",
      cost_body: `Everything above ran in <b>${OV.calendar_days} active days</b>: ${OV.total_worker_runs.toLocaleString("en-US")} model runs, about ${Math.round(OV.total_worker_hours)} worker-hours, up to ${OV.max_parallel_workers} at once. At typical frontier API prices, a standard paper costs about <b>$${costStd.toFixed(0)}</b> and a hard one about <b>$${costHigh.toFixed(0)}</b> (medians).`,
      daily_cap: "Model runs per day",
      cost_more: "Per-role numbers",
      th: ["Role", "Runs", "Success", "Avg. min", "Total hrs"],
      foot_code: "Code (MIT)",
      foot_ai: "Every paper here was produced with AI assistance and says so. Machine-readable list for other pipelines:",
      lang_btn: "中文",
    },
    zh: {
      nav_results: "成果",
      nav_how: "工作方式",
      cta_papers: "浏览论文",
      cta_code: "查看代码",
      field_label: "领域",
      cut: (n) => `${n} 个看似完成的证明在这里被拦下`,
      nav_papers: "论文",
      title: "AI 能做出站得住脚的数学研究吗？",
      lede: "我搭了一套流程来验证这件事：模型负责提出并证明结果；在动笔写论文之前，独立代码和另一个模型会想尽办法推翻每一个证明。",
      stats: [
        [PAPERS.length, "篇 Zenodo 预印本"],
        [nSub, "篇已投期刊"],
        [OV.total_projects, "个尝试过的问题"],
      ],
      feat_title: "三个正在审稿的结果",
      submitted_to: "已投",
      target: "目标期刊：",
      work: (p) => `${p.runs} 次模型调用 · ${hrs(p.worker_minutes)} · 约 $${paperUsd(p).toFixed(0)}`,
      how_title: "工作方式",
      how_note: "每一步通过了才能进下一步。进度条是 100 个问题里通过这一步的数量。",
      steps: [
        ["选一个公开问题", "先查文献，确认没人解决过，也不是已知结果的简单推论。", F["G0 Registered"], runsOf("scout_high", "speedtest")],
        ["证明", "模型写出证明，难题会从几条路线分别尝试。", F["G1 Proved"], runsOf("prove", "weigh")],
        ["想办法推翻它", `另写一份代码从头重算所有有限验证；另一个不共享上下文的模型专门找漏洞。`, F["G2 Verified & Red-Teamed"], runsOf("verify", "redteam", "redteam2")],
        ["老实选期刊", "先和目标期刊近期至少五篇论文逐篇比较，再让模拟审稿人按该刊标准审一遍。", F["G3 Venue Calibrated"], runsOf("calibrate", "referee")],
        ["写作、审稿、签字", "到这一步才写 LaTeX。模拟审稿人再审一遍成稿，我核对关键步骤后才发布。", F["G4 Drafted & Bundled"], runsOf("draft", "referee_draft")],
      ],
      passed: "通过",
      runs_lbl: "次调用",
      after_steps: `最终 <b>${F["Zenodo Published (DOI)"]}</b> 篇公开为预印本，<b>${F["Journal Submitted"]}</b> 篇投给了期刊，每篇投的都是不同期刊。`,
      papers_title: "论文",
      search: "搜索",
      spread: `等级指目标期刊的档次：L3 方向旗舰刊，L2 扎实专业刊，L1 综合刊。共涉及 ${nVenues} 本不同期刊。`,
      chips: { ALL: "全部", SUB: "已投稿", L3: "L3", L2: "L2", L1: "L1", CODE: "含代码" },
      all_fields: "全部领域",
      more: (n) => `显示全部 ${n} 篇`,
      less: "收起",
      empty: "没有匹配的论文。",
      facts: (p) => `${p.runs} 次模型调用 · 算力 ${hrs(p.worker_minutes)} · 约 $${paperUsd(p).toFixed(2)} · ${p.bib_count} 篇参考文献${p.msc ? " · MSC " + p.msc : ""}`,
      paper_page: "论文页与 BibTeX",
      audit_dossier: "拷打档案与验算代码",
      audit_line: (a) =>
        `实证审验：${a.redteams} 轮独立冷红队 · 排除 ${a.reductions} 项经典归约 · ${a.scripts} 份可运行验算脚本${a.referee ? " · 模拟审稿：" + a.referee : ""}`,
      copy: "复制引用",
      copied: "已复制",
      has_code: "附验证代码。",
      cost_title: "花了多少",
      cost_body: `以上全部在 <b>${OV.calendar_days} 个工作日</b>内完成：${OV.total_worker_runs.toLocaleString("en-US")} 次模型调用，约 ${Math.round(OV.total_worker_hours)} 机时，最多 ${OV.max_parallel_workers} 路并行。按常见前沿模型 API 价格折算，一篇普通论文约 <b>$${costStd.toFixed(0)}</b>，一篇难题论文约 <b>$${costHigh.toFixed(0)}</b>（中位数）。`,
      daily_cap: "每日模型调用次数",
      cost_more: "各角色明细",
      th: ["角色", "调用", "成功率", "平均分钟", "总机时"],
      foot_code: "代码（MIT）",
      foot_ai: "这里每篇论文都在 AI 辅助下完成，并在文中注明。供其他流程读取的机器可读列表：",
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
  const TIER_RANK = { L3: 3, L2: 2, L1: 1, L0: 0 };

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
          { left: "$", right: "$", display: false },
          { left: "\\(", right: "\\)", display: false },
        ],
        throwOnError: false,
      });
    } catch (_) {}
  }

  function renderStatic() {
    const L = t();
    document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const v = L[el.dataset.i18n];
      if (typeof v === "string") el.textContent = v;
    });
    $("lang").textContent = L.lang_btn;
    $("q").placeholder = L.search;
    $("cost-body").innerHTML = L.cost_body;
    $("after-steps").innerHTML = L.after_steps;

    $("stats").innerHTML = L.stats.map(([n, s]) => `<li><b>${n}</b><span>${esc(s)}</span></li>`).join("");

    // featured results
    $("featured").innerHTML = FEATURED.map((f) => {
      const p = PAPERS.find((x) => x.id === f.id);
      if (!p) return "";
      return `<article class="feat">
          <div class="feat-tags"><span class="tag">${esc(p.tier)}</span><span class="tag plain">${esc(fieldName(p))}</span></div>
          <p class="feat-claim">${esc(f[lang])}</p>
          <a class="feat-title" href="papers/${esc(p.id)}.html">${esc(p.title)}</a>
          <div class="feat-foot">${venueLine(p, L)}<span class="feat-work">${esc(L.work(p))}</span></div>
        </article>`;
    }).join("");
    typeset($("featured"));

    // steps with pass counts
    const max = OV.total_projects;
    $("steps").innerHTML = L.steps
      .map(
        ([h, p, n, r], i) => {
          const prev = i ? L.steps[i - 1][2] : max;
          const cut = i === 2 && prev > n;
          return `<li class="step ${cut ? "cut" : ""}">
          <span class="step-n">${i + 1}</span>
          <strong>${esc(h)}</strong><p>${esc(p)}</p>
          ${cut ? `<span class="cut-note">${esc(L.cut(prev - n))}</span>` : ""}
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
    const tiers = ["L3", "L2", "L1"];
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
        .map((r) => `<tr><td>${esc(r.role)}</td><td>${r.runs}</td><td>${r.ok_rate}%</td><td>${r.avg_minutes}</td><td>${r.total_hours}</td></tr>`)
        .join("") +
      `</tbody></table></div>`;
  }

  function renderChips() {
    const L = t();
    const count = {
      ALL: PAPERS.length,
      SUB: nSub,
      L3: tierCount("L3"),
      L2: tierCount("L2"),
      L1: tierCount("L1"),
      CODE: PAPERS.filter((p) => p.has_code).length,
    };
    $("chips").innerHTML = Object.keys(L.chips)
      .map((k) => `<button type="button" class="chip ${k === filter ? "on" : ""}" data-k="${k}">${esc(L.chips[k])} ${count[k]}</button>`)
      .join("");
    $("chips").querySelectorAll(".chip").forEach((b) =>
      b.addEventListener("click", () => {
        filter = b.dataset.k;
        openId = null;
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
        renderChips();
        renderList();
      })
    );
  }

  function citation(p) {
    return `Yiheng Fang (${(p.published_date || "2026").slice(0, 4)}). ${p.title}. Zenodo. https://doi.org/${p.doi}`;
  }

  function renderList() {
    const L = t();
    const q = query.trim().toLowerCase();
    const rows = PAPERS.filter((p) => {
      if (filter === "SUB" && p.status !== "Submitted") return false;
      if (filter === "CODE" && !p.has_code) return false;
      if (["L3", "L2", "L1"].includes(filter) && p.tier !== filter) return false;
      if (field !== "ALL" && p.bucket !== field) return false;
      if (q && !`${p.title} ${p.venue} ${p.doi} ${p.domain} ${BUCKET_EN[p.bucket] || ""} ${p.bucket} ${(p.keywords || []).join(" ")}`.toLowerCase().includes(q)) return false;
      return true;
    }).sort(
      (a, b) =>
        (b.status === "Submitted") - (a.status === "Submitted") ||
        TIER_RANK[b.tier] - TIER_RANK[a.tier] ||
        a.title.localeCompare(b.title)
    );

    const limited = !showAll && !q && rows.length > PAGE;
    const shown = limited ? rows.slice(0, PAGE) : rows;

    $("list").innerHTML = shown.length
      ? shown
          .map((p) => {
            const open = p.id === openId;
            const detail = open
              ? `<div class="p-detail">
                  <p>${esc(p.abstract)}${p.has_code ? " " + esc(L.has_code) : ""}</p>
                  ${p.audit_stats ? `<p class="p-facts">${esc(L.audit_line(p.audit_stats))}</p>` : ""}
                  <p class="p-facts">${esc(L.facts(p))}</p>
                  <div class="p-links">
                    <a href="${esc(p.zenodo_url)}" target="_blank" rel="noopener">Zenodo</a>
                    <a href="papers/${esc(p.id)}.html">${esc(L.paper_page)}</a>
                    <a href="papers/${esc(p.id)}.html#audit-dossier">${esc(L.audit_dossier)}</a>
                    ${p.hal_url ? `<a href="${esc(p.hal_url)}" target="_blank" rel="noopener">HAL</a>` : ""}
                    <button type="button" class="copy" data-cite="${esc(citation(p))}">${esc(L.copy)}</button>
                  </div>
                </div>`
              : "";
            return `<li class="paper">
                <button type="button" class="paper-btn" data-id="${esc(p.id)}" aria-expanded="${open}">
                  <span class="p-title">${esc(p.title)}</span>
                  <span class="tier ${esc(p.tier)}">${esc(p.tier)}</span>
                  <span class="p-meta">${venueLine(p, L)} · ${esc(fieldName(p))}</span>
                  <span class="p-hrs">${hrs(p.worker_minutes)}</span>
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
    typeset($("featured"));
    typeset($("list"));
  });
})();
