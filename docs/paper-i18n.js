(() => {
  const TRACK_ZH = {
    "Top-Tier Sprint": "高刊冲刺线",
    "Slim": "Slim 精简线",
    "High Track": "冲击档",
    "Standard Track": "标准档",
  };
  const REF_ZH = {
    ACCEPT: "建议接收",
    MINOR_REVISION: "小修",
    MAJOR_REVISION: "大修（见注）",
    REVISED_AND_SUBMITTED: "修订后已投稿",
  };
  const FIELD_ZH = {
    "Geometry": "几何",
    "Analysis & Special Functions": "分析/特殊函数",
    "Game Theory & Social Choice": "博弈/社会选择",
    "Numerical Analysis": "数值",
    "Number Theory": "数论",
    "Probability & Statistics": "概率/统计",
    "Combinatorics & Graph Theory": "组合/图论",
    "Coding, Designs & Finite Fields": "编码/设计/有限域",
    "Operations Research & Optimization": "运筹/优化",
  };

  let lang = "en";
  try {
    if (localStorage.getItem("ar-lang") === "zh") lang = "zh";
  } catch (_) {}

  function applyLang() {
    document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
    const btn = document.getElementById("paper-lang");
    if (btn) btn.textContent = lang === "zh" ? "EN" : "中文";
    document.querySelectorAll("[data-en][data-zh]").forEach((el) => {
      el.textContent = lang === "zh" ? el.dataset.zh : el.dataset.en;
    });
    document.querySelectorAll("[data-field-en]").forEach((el) => {
      const en = el.dataset.fieldEn;
      el.textContent = lang === "zh" ? FIELD_ZH[en] || en : en;
    });
    document.querySelectorAll("[data-track-en]").forEach((el) => {
      const en = el.dataset.trackEn;
      el.textContent = lang === "zh" ? TRACK_ZH[en] || en : en;
    });
    document.querySelectorAll("[data-ref-code]").forEach((el) => {
      const code = el.dataset.refCode;
      const prefixEn = el.dataset.refPrefixEn || "";
      const prefixZh = el.dataset.refPrefixZh || "";
      el.textContent = lang === "zh" ? prefixZh + (REF_ZH[code] || code) : prefixEn + code;
    });
  }

  function wireCopyBib() {
    const btn = document.getElementById("copy-bib");
    const box = document.getElementById("bibtex-pre");
    if (!btn || !box) return;
    btn.addEventListener("click", () => {
      try {
        navigator.clipboard.writeText(box.textContent || "");
      } catch (_) {}
      const orig = btn.textContent;
      btn.textContent = lang === "zh" ? "已复制" : "Copied";
      setTimeout(() => {
        btn.textContent = lang === "zh" ? btn.dataset.zh : btn.dataset.en;
      }, 1500);
    });
  }

  function init() {
    const btn = document.getElementById("paper-lang");
    if (btn) {
      btn.addEventListener("click", () => {
        lang = lang === "en" ? "zh" : "en";
        try {
          localStorage.setItem("ar-lang", lang);
        } catch (_) {}
        applyLang();
      });
    }
    applyLang();
    wireCopyBib();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
