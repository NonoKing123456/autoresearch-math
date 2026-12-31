# Verification & Adversarial Audit Dossier
## `paper-static-percolation-optimal-bias-a7e93db2bdb4`

> **Verification Status**: Automated Dual-Model Cold Audit (`gpt-6.2-astra` + `gpt-6.3-astra`) + Host LaTeX Build + Cold Referee (`ACCEPT`) — **Pending Final Human Mathematician Sign-Off**.
> **Target Calibration**: **L3 (Annals of Applied Probability)** · Backup: **L3 (Stochastic Processes and their Applications)** · Desk-Reject Risk: `LOW`

---

## 1. Main Theorem & Scope Integrity
- **Scope Narrowed from Motivating Problem**: `YES`
- **Proved Theorem**: # 高密度伯努利渗流无限簇上有偏随机游走速度的一致可微展开、局部单调性与曲率反例
**PROVED · 2026-12-27**　独立题 paper-static-percolation-optimal-bias-a7e93db2bdb4。背景为 [Ben Arous 与 Fribergh，§4.3.1，Questions 4.1–4.3](https://arxiv.org/pdf/1406.5076v1#page=47)。
保留并扩展高密度正偏置紧区间的一致 C¹ 展开及严格递增性。构造多尺度方向，证明全局对数凹性和倒速度凸性均不能作为一般单峰性证明。
## 1. 模型
设整数 $d\ge2$，$\mathcal E=\{\pm e_i:1\le i\le d\}$ 为坐标单位步集。在 $\mathbb Z^d$ 最近邻无向边上独立地以概率 $p=1-q$ 开边。令 $I$ 为原点开放分量无限，$p_c(d)=\inf\{p:\mathbb P_p(I)>0\}$。取 $p_c(d)<p<1$，条件于原点属于唯一无限开放簇。给定 $\|u\|_2=1$、$\lambda>0$，记 $h(x)=u\cdot x$。开放边电导 $c_{xy}=e^{\lambda(h(x)+h(y))}$，闭边电导为零。离散时间游走从 $X_0=0$ 出发，以 $c_{xy}/\sum_{z\sim x} c_{xz}$ 转移。未条件化时孤点吸收。记 $V(\lambda,p,u)=\lim_n X_n/n$ 为确定的几乎处处极限，$v=\|V\|_2$，对 $v,F$ 的撇号表示固定密度和方向的 $\lambda$ 导数。全开格仅用作展开端点。
## 2. 定理
**定理 1。** 对任意 $0<a<b<\infty$，存在 $p_0\in(p_c(d),1)$ 和 $C<\infty$，只依赖 $d,a,b$。对所有 $p_0<p<1$、全部单位向量 $u$，在 $[a,b]$ 上 $v>0,\ v'>0$。令
$$
 F_i(\lambda,u)=\frac{\sinh(\lambda u_i)}{\sum_j\cosh(\lambda u_j)},\qquad
 G(\lambda,u)=\lim_{q\downarrow0}\frac{V(\lambda,1-q,u)-F
- **Scope Audit Note**: 随机环境中有偏随机游走的定量正则性与单调性研究长文。核心贡献是高密度静态退化电导模型中增长偏置窗口内的双参数严格单调性、两个方向下确界的匹配衰减指数及逐方向密度响应估计。统一 C² 展开提供证明基础，多尺度曲率反例提供补充应用。按照最终定理及两份独立评审记录评估，研究分量支持 L3。三份证明附录未包含在本次可读快照中，数学完整性判断依赖所给评审及验证记录，未经本席逐行复审。

## 2. Adversarial Stress-Test Record (What Tried to Break This Proof)
### Caught & Resolved During Pipeline Review
- `2026-12-29T12:34:56Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision
- `2026-12-29T12:44:47Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision
- `2026-12-31T06:14:35Z` — `referee_draft` flagged **`MAJOR_REVISION`**, triggering targeted manuscript revision

### Independent Cold-Review Clearances
- **[Prior Cold Audit 1] Strongest Objection Tested**: 最可能使三个定理同时失效的是 (A7) 的条件化。如果候选步还向新半空间泄露了别的边状态，后续块的权重就不能写成 w*，对该权重逐项求导也失去依据。我按边的两个端点重新核对：到达严格纪录点 x 前，历次出发点高度都小于 h(x)，故此前所查边的两端都低于 h(x)+m。从 x 出发时恰有最大增量方向的边触及这个新高度。候选事件把这一整组固定为开边，平移后正好是预置集 B，并列方向也全部计入。因此在非负前缀后成功的联合权重为 w*·s，条件于 E 再除以 s，得到 (A7)。

我还核对了这一分解对增长窗口是否足够强。A5 中用同一 λ 比较两端可逆权后，吸收终点项所需的 R₀ 与 b 无关。取 n≥exp(K₂b)，能量估计中的 n 次幂为 2/25+2/16<1/4。将密度平移 ε/t 后，两次密度求导至多额外付出常数倍 ε⁻²；在 i=j=2 时，再乘块长的级数仍由 e^{Cb}∑t⁻¹³ 控制。取 b=c log(1/q) 且 1/c>L′+2，误差 qe^{L′b} 除以 e^{-2b} 后趋零。因此可在固定矩形中先取偏导，再代入窗口。

对 (2a)，接近坐标轴时 1−max x_i 可趋零，是另一处需要保留的分母。下界用 1−ā≤3(1−max x_i)。上界配对时 i≠j 且 a_i+a_j≤1，故两个分母至少一个达到 1/2，另一个由各轴的逃逸概率控制在常数倍 1−max x_i 以上。这样只损失一次该分母，与 (2a) 一致。三个 Python 文件仅按快照审读，未执行。algebra.py 检查有理函数恒等式，geometry.py 和 one_edge.py 检查有限盒或有限步情形。上述判断依据解析证明。
- **[Prior Cold Audit 1] Classical Reduction Ruled Out (RULED_OUT)**: **由 Fribergh 定理 2.2 的高密度展开直接求导，推出定理 1 和定理 3。** — 取 ℓ=λu、ε=q，原定理的单闭边系数逐项等于本文 (B1)。但其余项是固定 ℓ 的 o(q)。即使把函数值误差加强到一致 O(q²)，余项 q²sin(λ/q²) 的 λ 导数仍可达 1。原文注 2.3 比较两个预先固定的偏置，允许密度阈值依赖这两个偏置。[Fribergh，定理 2.2、注 2.3 及式 (7.36) 后的展开](https://arxiv.org/pdf/0812.2532v2) Clearance: 对已知展开作差商缺少导数控制，也不能让两偏置合并后保留同一个密度阈值。本文 (A9) 提供了这一额外估计。
- **[Prior Cold Audit 1] Classical Reduction Ruled Out (RULED_OUT)**: **用已有再生时刻矩界对速度商求导，直接得到定理 1 和定理 3 的一致估计。** — Sznitman 的定理 2.4 已给出再生结构，其构造甚至包含并列最大步对应的预置开边。命题 3.3 的矩界针对弱偏置。Fribergh–Hammond 定理 4.3 给出固定参数下由陷阱指数决定的再生尾界。把速度写成 E[块位移]/E[块长] 后，分子、分母仍有随 q 变化的块律。移至 q+ε/t 后求和需要对该族块律的共同上界，而增长窗口还要求追踪上界随偏置上限 b 的增长。[Sznitman，§§2–3](https://doi.org/10.1007/s00220-003-0896-3)；[Fribergh–Hammond，定理 4.3](https://arxiv.org/pdf/1103.1371v4) Clearance: 已有结果给出速度商并解释固定参数下何时有矩。直接套用商法则得不到 (A10) 所需的 e^{Lb} 混合导数界。
- **[Prior Cold Audit 1] Classical Reduction Ruled Out (RULED_OUT)**: **由 Fribergh 命题 2.1 的端点公式和凸性直接推出定理 3。** — 这个化约能走到任意方向的端点严格正号。将该命题与 F 点乘并按轴配对，得到 (B8)。可逆性给出 a_i≥Hx_i。以 x_i²/S 加权应用 Jensen 不等式，分子至少为 H(T₃−S²)，而 S²≤L₁T₃、L₁<1。因而 −F·G>0。原命题中要求各非零 x_i≥S 的充分条件确实可以去掉。[Fribergh，命题 2.1、注 2.1 及 §9](https://arxiv.org/pdf/0812.2532v2) Clearance: 这个简短推导只涉及 p=1。它没有给出 (2a) 的匹配上界、方向下确界的两个精确指数，或向 p<1 的一致转移。
- **[Prior Cold Audit 1] Classical Reduction Ruled Out (RULED_OUT)**: **由全开格速度的显式公式和高密度连续性直接推出定理 2。** — 在附录 C4 的尺度上重算，记 ℓ=log W_m、z=e^{-s}、D=mz/(m+z)²。在 z=3/4 处，ℓ″/D≥1/2 而 (ℓ′)²/D≤3/64，故倒数曲率严格为负。在 z=1/4 处，ℓ″/D≤25/32−1<0，倒数曲率严格为正。一般的函数值收敛只能传递固定点的函数值差，无法传递这些固定内点的二阶导数符号。[已知的固定偏置高密度极限，定理 2.2](https://arxiv.org/pdf/0812.2532v2) Clearance: C4 先固定同一个方向及全部 d−1 对内点，再使用定理 1 的 C² 收敛。由既有函数值展开不能省去这一步。
- **[Prior Cold Audit 2] Strongest Objection Tested**: 最强质疑是附录A3的(A7)是否把依赖无限未来的成功事件错误地当成停时，从而使整个可微展开失效。独立检查后，该质疑已消除。严格纪录处此前所有出发点高度均小于h(x)，故旧查询边的端点高度严格小于h(x)+m。当前查询中恰有最大增量方向组接触新半空间，平移后正好为预置边组，并列方向也成立。此前各次失败均由有限历史判定。候选成功后有限分量必然返回较低点，故成功蕴含I。预置非负前缀下成功又蕴含E，分子与条件概率中的s恰好抵消，得到(A7)。独立复核其余关键估计，盒割连通性的方格奇偶论证成立，终点权比在R≥2√d时可用2d exp(−αR/√d)控制，能量指数2/25+2/16<1/4，(A5)的长失败项为O(n^{−98/5})，(A9)乘块长后的最坏幂为t^{−13}。因此(A10)和固定矩形上的求导足以使窗口误差为o(e^{−2b})。附录B的折现公式与单边列和分别处理了导数极限交换和无向边重复计数，开边密度导数符号为−F·G/w。附录C中1−ā≤3(1−x₁)，两个不同坐标的分母乘积至少为常数乘1−x₁，避免了轴向极限的额外损失。分情形下界及轴、全对角、双坐标方向上界给出所列指数，包括零坐标和并列方向。曲率参数z=3/4时ℓ''/D≥1/2且(ℓ')²/D≤3/64，z=1/4时ℓ''/D≤−7/32。先固定尺度参数再取p趋于1满足定理2的量词。三份脚本仅按快照静态审读，未执行。algebra.py使用符号有理运算，geometry.py仅覆盖有限盒及有限路径，one_edge.py使用Fraction验证有限步公式。证明本身不依赖这些程序或任何执行结果。
- **[Prior Cold Audit 2] Classical Reduction Ruled Out (RULED_OUT)**: **定理1、3由 Fribergh 定理2.2及命题2.1直接求导推出。[原文](https://arxiv.org/pdf/0812.2532v2)，DOI 10.1214/09-AOP521。** — 核对定理2.2及证明中式(7.26)、(7.32)、(7.36)后的最终展开。旧结果给出固定非零偏置下的一阶系数和o(q)余项。式(7.32)的一致性针对折现参数δ。尝试直接对旧展开求导时，余项没有所需的导数控制。例如q²sin(λ/q²)甚至具有一致O(q²)函数值界，其λ导数仍可为常数量级。 Clearance: 旧展开不能直接推出一致二阶偏置导数、正q处密度导数或增长窗口。附录A的混合导数估计补充了实质性条件。
- **[Prior Cold Audit 2] Classical Reduction Ruled Out (RULED_OUT)**: **定理3由 Fribergh 命题2.1的端点公式加标准凸性不等式推出。[原文第4页及第63页](https://arxiv.org/pdf/0812.2532v2#page=4)。** — 确实存在短推导得到部分结论。用可逆性配对得a_i≥Hx_i及Σa_i=1，令ω_i=x_i²/S，则ā≥HT₃/S≥HS/L₁>HS。对(t−HS)/(1−t)用Jensen不等式即得−F·G≥H(T₃−S²)/(1−ā)>0。该推导消除了旧命题的坐标条件，但只给出全开端点的符号。 Clearance: 该短推导没有给出(2a)的反向估计、两个方向下确界的匹配指数及向正q增长窗口的统一转移。端点正号应与完整定理3的贡献区分。
- **[Prior Cold Audit 2] Classical Reduction Ruled Out (RULED_OUT)**: **定理1、3由 Sznitman 再生定理和 Fribergh–Hammond 再生尾界配合逐项求导推出。[Sznitman 原文](https://www.research-collection.ethz.ch/server/api/core/bitstreams/5fbc02fd-38fd-43f8-80b6-573a849ffcdd/content)，[Fribergh–Hammond 原文](https://arxiv.org/pdf/1103.1371v4)。** — Sznitman 定理2.4给出独立再生块，命题3.3在λ≤λ_m(d,p)≤1时给出有限m阶矩。Fribergh–Hammond 定理4.3给出尾界Ct^{−(1−ε)γ}。这容许固定参数的矩推断。尝试将再生商公式对q求导时，还需要控制q=0处的闭边权、参数变化后的尾界常数和预置条件的归一化。旧构造还引入依赖无限连通性的J_x及后方无限路径条件。 Clearance: 所查定理没有提供附录A所需的有限前缀权控制及随b至多指数增长的统一常数。仅用再生尾指数和商法则无法完成该归约。
- **[Prior Cold Audit 2] Classical Reduction Ruled Out (RULED_OUT)**: **定理1及偏置单调性由小无序随机环境速度展开或一致椭圆电导单调性推出。[Sabot 定理1](https://arxiv.org/pdf/math/0302076)，[Berger–Gantert–Nagel 定理1、3](https://arxiv.org/pdf/1704.08844)。** — Sabot 假设各点转移核独立同分布，形式为p₀+γξ且扰动一致有界并保持椭圆性。Berger–Gantert–Nagel 的单调性定理要求所有电导落在[1−δ₀,1+δ₀]，可微性定理仍要求一致椭圆性。这里每个q>0都允许零电导，相邻转移核还共享同一条边。 Clearance: 令闭边概率趋零不能满足一致小振幅或独立点核假设。把闭边替换为小正电导也没有可直接使用的一致退化极限估计。
- **[Prior Cold Audit 2] Classical Reduction Ruled Out (RULED_OUT)**: **定理3的密度单调性由二值随机环境耦合定理推出。[Holmes–Salisbury 定理1.7](https://arxiv.org/pdf/1105.5105)，[Holmes–Sun 定理1.2](https://arxiv.org/pdf/1005.0927)。** — 前者要求每个格点独立抽取两种转移核之一，结论是各速度坐标关于混合参数单调。后者要求独立点环境、特定坐标分解及支撑限制。伯努利边虽然只有两种状态，归一化后的点转移核却有多种可能，且相邻点相关。 Clearance: 两种耦合的基本随机对象均与本模型不符，坐标单调也不足以给出所声明的欧氏速度导数精确量级。
- **[Cold Audit A (gpt-6.2-astra, Adversarial + Code)] Verdict: PASS**: Verified PASS in AutoResearch 4.0 G2 cold audit.
- **[Cold Audit B (gpt-6.3-astra, Independent Math + Novelty)] Verdict: PASS**: Verified PASS in AutoResearch 4.0 G2 dual cold audit.

## 3. Novelty Boundary & Prior-Work Comparison
随机环境中有偏随机游走的定量正则性与单调性研究长文。核心贡献是高密度静态退化电导模型中增长偏置窗口内的双参数严格单调性、两个方向下确界的匹配衰减指数及逐方向密度响应估计。统一 C² 展开提供证明基础，多尺度曲率反例提供补充应用。按照最终定理及两份独立评审记录评估，研究分量支持 L3。三份证明附录未包含在本次可读快照中，数学完整性判断依赖所给评审及验证记录，未经本席逐行复审。


## 4. Reproducible Computational Verification
Bundled verification scripts in `./verify/` (run with `python3 verify/<script>`):
- `python3 verify/algebra.py`
- `python3 verify/geometry.py`
- `python3 verify/one_edge.py`

## 5. Manuscript Build & Cold Referee Summary
- **LaTeX Build**: `pdflatex + bibtex` passed (`main.pdf`: `302,905` bytes, `0` undefined citations, `0` undefined references, `0` severe overfull boxes).
- **Cold Referee (`gpt-6.2-astra`)**: **`ACCEPT`** — The regeneration argument supports the uniform O(q²) remainder through two bias derivatives. The covariance identity then gives strict increase of the Euclidean speed, and the separated-scale construction gives both curvature sign changes at the stated ordered points in every dimension. The manuscript credits Fribergh for the pointwise first-order coefficient and leaves global unimodality open. I found no mathematical blocker, apparent citation problem, or internal audit language in the abstract or introduction.

## 6. 20-Minute Human Expert Reading Map
1. Lemmas 2.2–2.4. Trace the two cases in the Dirichlet form estimate. On a large component, the gain in endpoint height absorbs the endpoint term. On a small prescribed component, the path ends at −e_*, where the killed test function vanishes. The latter case is needed for the unconditional downcrossing bound.
2. Lemma 2.5 and Proposition 2.1. At a candidate, the maximal-increment edges from its predecessor are exactly the previously examined edges touching the new half-space. Prescribing all ties gives the same future success probability s at every candidate and explains its cancellation in the subsequent block law.
3. Lemma 2.6 and Theorem 1. The shift to q′ = q + ε/t controls differentiated history weights even at q = 0. After including the block length, the largest required mixed derivative is bounded by a summable C t⁻¹³, which justifies the differentiated Taylor remainder.
4. Lemma 3.1 and Theorem 1. For a signed step e, F·e = sinh(λh(e))/Z preserves the ordering by height. The pair e_*, −e_* gives strict positivity, and compactness supplies a common lower bound for the full-lattice speed derivative over all directions.
5. Theorem 2. At z = 3/4 the profile satisfies ℓ″ > (ℓ′)², which gives the negative reciprocal curvature as well as positive log curvature. At z = 1/4, ℓ″ < 0 reverses both signs. The proof fixes one direction and all d−1 disjoint intervals before transferring the signs by C² convergence.

---
_AI Assistance Transparency: This manuscript and verification dossier were developed with OpenAI Codex (`gpt-6.3-astra` / `gpt-6.2-astra`) under an isolated dual-model cold-audit pipeline. All artifacts are published openly for independent community inspection._
