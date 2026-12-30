# Verification & Adversarial Audit Dossier
## `paper-contact-configuration-tree-extinctio-9fb08198ed32`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Random Structures & Algorithms)** · Backup: **L2 (Electronic Journal of Probability)** · Desk-Reject Risk: `MEDIUM`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `NO`
- **Proved Theorem**: 在登记的全部度分布假设下，对每个固定的严格树次临界速率 0≤λ<λ_g，两种未条件化树均满足 EN<∞、EN_*<∞，且配置多重图从全占据出发满足 log(1+T_{λ,n})/√n→0（依概率，沿全部允许的 n）。
- **Scope Audit Note**: The final theorem preserves both unconditional tree expectations, every fixed strictly subcritical rate, the original degree assumptions, and the full configuration multigraph along every admissible subsequence. The infinite-second-moment case is legitimately vacuous for positive strictly subcritical rates. No unregistered parent claim is asserted. The supplied proof ends during §5.3, and workspace restrictions prevented inspection of the remainder. This verdict assesses scope, novelty and venue suitability without certifying the complete proof.

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:28:09Z` — `prove` R2 returned **`PROVED`** -> `AUDIT`
- `2026-12-29T12:49:53Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: 登记命题的三项结论均成立。引理 2 的关键独立性成立，即使额外箭头早于停止时刻，选取启动边和时刻也只读取已访点的资料，因此各启动子树仍有独立原律。星号树的换根等式保留了命中方向，无需假设 H(x,y)=H(y,x)；有界子数论证也覆盖了确定子数的正则树情形。在配置模型上，首次发现即跨过阈值的大度顶点已计入尾项，碰撞项由 E[(S∧k)²]=o(k) 控制。取 k⌈量级为 √n⌉时，两项合计为 o(n⁻¹ᐟ²)，足以推出全图灭绝界。零速率、无穷二阶矩及纯奇度律的允许子序列均已核查。新脚本 verify/audit_a_check.py 通过了 54 个停时繁殖检验、1,209 个重启不等式、9,420 个生成元对偶恒等式、48 个删枝命中检验及 21 个奇偶归一化检验。原脚本复跑结果与报告一致。
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: 独立审查通过。证明覆盖登记的全部假设，未发现实质性数学漏洞。引理 2 的未访子树独立性、引理 3 的质量输运及最大度顶点分类论证均成立。引理 4 的前缀测度比较在 j≤k=O(√n) 上一致有效，且 ES<∞ 足以推出首次碰撞与总度截停的加权概率为 o(n^{-1/2})。偶和条件、无穷二阶矩情形、零速率及最终分段灭绝估计均已妥善处理。实时文献检索未发现完整命题已有证明或属于已有定理的直接推论。严格次临界范围内的两种树访问期望有限性及全图 √n 尺度灭绝界构成非平凡贡献。

## 3. Novelty Boundary & Prior-Work Comparison
Fresh searches found no prior theorem establishing the complete result. The closest competitor is [Jahnel–Lüchtrath–Mönch, revised June 2026](https://arxiv.org/pdf/2505.22471), whose Theorem 1.6 and Corollary 1.7 establish the exponential-scale threshold for the giant component. The proposed square-root exponent is a substantive quantitative improvement. Seven published benchmarks support calibration. [Bhamidi et al., Annals of Probability 2021](https://doi.org/10.1214/20-AOP1451) characterize positivity of the tree threshold and establish short survival for sufficiently small rates. [Nam–Nguyen–Sly, Transactions AMS 2022](https://doi.org/10.1090/tran/8399) obtain critical-value asymptotics and formulate the stronger polynomial-survival conjecture. [Nguyen–Sly, Advances in Mathematics 2025](https://doi.org/10.1016/j.aim.2024.110102) obtain sharper polynomial bounds under restrictive rate and moment conditions. [Huang, EJP 2020](https://doi.org/10.1214/20-EJP483) provides a relevant branching construction for supercritical growth, leaving the proposed subcritical range estimates distinct. [Seiler–Sturm, EJP 2023](https://doi.org/10.1214/23-EJP1042) establish phase-transition results in dynamical random environments. [Gomes et al., RSA 2026](https://doi.org/10.1002/rsa.70060) establish extinction for small rates on an unbounded-degree long-range random graph. [Fernley, EJP 2026](https://doi.org/10.1214/26-EJP1559) identifies the second transition on random regular graphs. The all-subcritical range estimates and quantitative configuration-model transfer justify an L3 submission. The remaining distance to polynomial extinction limits the L4 case. RSA and EJP offer strong subject fit with different publishers, Wiley and IMS respectively.

### Specific Prior Results Checked Against This Theorem
- Nam–Nguyen–Sly 的 Conjecture 4、Theorem 5、Theorem 6.1 及 §7.2 涉及相邻阈值、附加条件下的灭绝界和额外箭头构造，未给出登记的完整结论。https://doi.org/10.1090/tran/8399
- Jahnel–Lüchtrath–Mönch 的 Theorem 1.6 与 Corollary 1.7 处理指数时间尺度；配置模型推论针对最大分量，未给出全图的平方根对数尺度界。https://arxiv.org/abs/2505.22471v2
- Nguyen–Sly 的 Theorem 1.3 给出多项式灭绝上界，要求 E[exp(10D)] 有限且感染率足够小，未覆盖全部严格树次临界速率。https://arxiv.org/abs/2205.03551v2
- [Nam–Nguyen–Sly, Critical value asymptotics for the contact process on random graphs](https://arxiv.org/pdf/1910.13958)，Conjecture 4、Theorem 5、§7.2。已有未访子树及增强传播的相关方法，但未给出本稿的一般严格次临界访问期望与全图灭绝界。
- [Jahnel–Lüchtrath–Mönch, Phase transitions for contact processes on sparse random graphs via metastability and local limits](https://arxiv.org/pdf/2505.22471)，Theorem 1.6、Corollary 1.7。确定最大连通分量的指数时间阈值，未提供本稿所需的 √n 尺度定量估计。
- [Nguyen–Sly, Subcritical epidemics on random graphs](https://arxiv.org/pdf/2205.03551)，Theorem 1.3。多项式上界要求充分小的感染率及额外指数矩条件。
- [Bhamidi–Nam–Nguyen–Sly, Survival and extinction of epidemics on random graphs with general degrees](https://arxiv.org/pdf/1902.03263)，Theorems 1–4。刻画次临界区间的存在性，一般度分布下的快速灭绝结果限于充分小的感染率。
- [Mourrat–Valesin, Phase transition of the contact process on random regular graphs](https://arxiv.org/pdf/1405.0865)，Theorems 1.2–1.3。覆盖正则图以及由最大度对应正则树阈值控制的特殊情形，未覆盖一般随机子数对应的全部严格次临界区间。
- [Huang, Exponential growth and continuous phase transitions for the contact process on trees](https://arxiv.org/pdf/1911.03330)。已有树上独立繁殖构造，主要研究超临界增长和临界行为，未给出本稿的两种未条件化访问期望结论。

## 4. Reproducible Computational Verification
All verification scripts are bundled in `./verify/` and were executed by the host in isolation:

| Script | Command | Exit | Key Output |
|---|---|---:|---|
| `audit_a_check.py` | `python3 verify/audit_a_check.py` | `0` | `Stopped-trial inequalities: 54 / Restart inequalities: 1209 / Generator duality identities: 9420 / Asymmetric edge hitting probabilities: 24` |
| `check_main.py` | `python3 verify/check_main.py` | `0` | `Pairings 23356, prefixes 804, loops 8599, parallel edges 8520 / Truncation cases 56314 / Sphere cases 440` |

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `276,779` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The proofs establish both annealed range bounds and the whole-graph extinction estimate for every fixed rate strictly below the tree survival threshold, along all admissible n. The strict inequality is used explicitly in Proposition 3.1. The abstract and introduction match the proved scope, and the AI-assistance disclosure identifies the work awaiting human verification. The bibliography is consistent with the discussion, though I have not independently verified the cited theorem numbers against the source texts.

## 6. 20-Minute Human Expert Reading Map
1. Lemma 2.1 and Proposition 3.1. Check that the bounded-offspring pruning rules out infinite mean when the threshold is positive. In the branching comparison, the stopped exploration uses only clocks and offspring at visited vertices, so each selected child subtree is fresh even when its trial starts before the stopping time.
2. Proposition 4.1. In the bounded, nonconstant offspring case, check that the off-path descendants used at successive landings are disjoint even when R exceeds j. This gives the chain bound needed to sum the hitting-probability inequality from V₀ = 0.
3. Proposition 4.1. For deterministic offspring, check how the bound on u_j and decay of g_t(j) give a uniform contraction of the weighted infected mass. The final restart argument counts every departure arrow while the root is infected, so each branch expectation is taken at a stopping time.
4. Lemma 5.2. Follow the factor D₁ and the partner probabilities through the sum over discovery labels. The resulting density bound is uniform through j ≤ k and permits the final discovered degree to overshoot the cutoff.
5. Proposition 5.1 and Theorem 1.1. Check that integrability of S makes the degree-weighted probability of a collision or cutoff o(n⁻¹ᐟ²). Time reversal then gives conditional expected infected mass o_P(√n), and the final block estimate yields the claimed logarithmic extinction scale.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._
