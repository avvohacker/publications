## 1. Introduction

### 1.1 The AI alignment crisis in social science domains

The rapid deployment of Large Language Models across high-stakes social science domains has created an unprecedented reliability crisis. Legal systems employ AI for case law analysis and contract review (Allega, 2025; Allega & Puzio, 2025b); economic institutions use machine learning for policy recommendations and market predictions; sociological research increasingly relies on computational text analysis; political science leverages AI for electoral forecasting and policy impact assessment. Yet these applications proceed without adequate validation frameworks capable of ensuring the methodological rigor, epistemological pluralism, and transparent accountability essential to social scientific inquiry (Allega & Puzio, 2025a).
The stakes are considerable. Social science reasoning shapes democratic governance, judicial decisions, economic policy, and institutional design. When AI systems provide analytical assistance in these domains, their outputs directly influence human welfare, social justice, and institutional legitimacy. Unlike entertainment or consumer applications where errors carry limited consequences, mistakes in social science AI applications can perpetuate systemic injustice, distort democratic deliberation, and undermine public trust in scientific expertise and democratic institutions.

Traditional alignment methodologies raise challenges in these settings. Reinforcement Learning from Human Feedback (RLHF), while successful for general-purpose language models, may not capture the methodological complexity specific to social science domains. These fields demand recognition of multiple valid interpretations rooted in competing theoretical frameworks, dynamic expertise evaluation that adapts to demonstrated competence, preservation of productive disagreement as epistemic information, and transparent reasoning paths that enable scientific scrutiny and democratic accountability.

### 1.2 Research objectives and contribution

This paper introduces Reinforcement Learning from Community Feedback (RLCF), a novel alignment paradigm specifically designed to address the documented inadequacies of RLHF for social science applications. Our primary contribution consists of four interconnected innovations:

- **First**, we establish a comprehensive critique of RLHF's fundamental limitations through synthesis of recent theoretical and empirical research. We examine documented risks of annotator bias, task simplification, preference collapse under particular model assumptions, and limited transparency; these motivate an alternative design but do not establish impossibility for every RLHF method.
- **Second**, we formalize four constitutional principles grounding the RLCF framework: *Dynamic Authority* (expertise continuously earned through demonstrated competence), *Preserved Uncertainty* (disagreement maintained as epistemic information), *Transparent Process* (all validation steps auditable and reproducible), and *Universal Expertise* (domain boundaries emergent rather than prescribed).
- **Third**, we provide mathematical formalization of these principles through novel algorithmic mechanisms: dynamic authority scoring combining credentials, track record, and recent performance; uncertainty-preserving aggregation using normalized Shannon entropy; six-dimensional bias detection; and probabilistic Devil's Advocate assignment.
- **Fourth**, we develop an evaluation framework for empirical validation once the system is implemented, specifying metrics for accuracy, calibration, bias, and pluralism preservation against RLHF baselines.

RLCF emerges not as an isolated innovation but as a convergent synthesis of multiple research trajectories: expert aggregation methodologies, constitutional AI governance, uncertainty quantification in machine learning, and participatory democratic design. By integrating insights from these diverse fields within a unified mathematical framework explicitly designed for social science epistemology, RLCF establishes foundations for sustainable AI ecosystems in domains requiring both computational power and methodological rigor (Allega, 2025; Allega & Puzio, 2025a).

## 2. Literature review

### 2.1 Reinforcement Learning from Human Feedback: state of the art

Reinforcement Learning from Human Feedback represents the dominant paradigm for aligning large language models with human preferences. The methodology emerged from foundational work by Christiano et al. (2017), who demonstrated that complex reinforcement learning tasks could be solved by learning from human preferences over trajectory segments rather than requiring manually specified
reward functions. Their key innovation involved training a reward model from pairwise comparisons of agent behavior, then using this learned reward model to train policies via standard RL algorithms. Stiennon et al. (2020) extended RLHF to language model alignment, specifically for text summarization tasks. They demonstrated that models trained to optimize human preference judgments significantly outperformed models trained on traditional metrics like ROUGE scores, even when the RLHF models were substantially smaller. This work established that learned reward models could capture subtle aspects of text quality that evade manual specification, paving the way for systems like InstructGPT and ChatGPT that rely fundamentally on RLHF alignment.

Bai et al. (2022) introduced Constitutional AI, an important refinement incorporating AI-generated feedback alongside human preferences. Their approach uses a set of principles (a "constitution") to guide AI critique of its own outputs, reducing reliance on human annotation while maintaining alignment with specified values. This work demonstrated that RLHF could be partially automated through self-supervision, though it retained the fundamental architecture of aggregating preferences into single reward signals.

Despite these successes in general-purpose alignment, mounting evidence suggests RLHF's limitations become critical when applied to domains requiring epistemological rigor, theoretical pluralism, and transparent accountability. The following subsection provides systematic analysis of these fundamental limitations.

### 2.2 Fundamental limitations of RLHF: a critical analysis

While RLHF has achieved remarkable success in aligning language models for general-purpose applications, recent theoretical and empirical research has identified three fundamental limitations that render this approach inadequate for social science domains requiring epistemic rigor, methodological pluralism, and transparent accountability. These limitations are not mere implementation challenges but rather structural properties of the RLHF paradigm that systematically undermine its applicability to complex analytical domains.

### 2.2.1 Annotator bias and task simplification

Traditional RLHF approaches can suffer from annotator bias and task simplification. Ouyang et al. (2022), Section 3.4, report agreement of 72.6% among training labelers and 77.3% among held-out labelers in their instruction-following study. Xiao et al. (2024) show that KL-regularized RLHF can inherit and amplify reference-model biases and, under certain conditions, produce preference collapse. Yu et al. (2024) identify shallow, non-robust factors in preference data that can lead to reward hacking, while Geva et al. (2019) document annotator-specific patterns in natural language understanding datasets. For social science applications requiring methodological sophistication, such bias risks penalizing analytical depth in favor of superficial clarity.

### 2.2.2 Epistemological collapse of pluralism

RLHF faces mathematical limitations regarding pluralism preservation. Chakraborty et al. (2024), Theorem 1 in Section 3.3, derive an alignment-gap bound under their stated model assumptions. In their controlled setting with a 10:1 majority-to-minority training ratio (Table 1), single-reward-model test accuracy was 71.6% for the majority group and 42% for the minority group. Sorensen et al. (2024) formalize three types of pluralism: Overton pluralism (spectrum of reasonable responses), steerable pluralism (orientation toward specific perspectives), and distributional pluralism (calibration to population diversity). Loss of such pluralism presents an epistemological challenge for social sciences where competing theoretical paradigms represent valid analytical frameworks.

### 2.2.3 Opacity and lack of interpretability

RLHF’s opaque reward models raise transparency concerns essential to scientific and democratic accountability. Casper et al. (2023) identify limitations including misspecification of preferences, spurious feature learning, and obstacles to evaluating learned reward models. Wang et al. (2024) document correlations between reward objectives and verbosity, and propose interpretable multi-objective reward modeling with mixture-of-experts gating and a verbosity adjustment. For social science applications requiring traceable reasoning and democratic scrutiny, opacity undermines scientific accountability.

### 2.3 Alternative approaches and positioning RLCF

Recent research has explored various alternatives to standard RLHF. Abiri (2025) proposes crowdsourcing constitutional principles as Public Constitutional AI; Huang et al. (2024) develop Collective Constitutional AI using public input to construct an AI constitution. Bakker et al. (2022) use language models and social welfare objectives to facilitate consensus among groups with diverse preferences. These approaches pursue distinct objectives from retaining expert disagreement as information. Chakraborty et al. (2024) propose MaxMin-RLHF for diverse preferences, whose practical applicability depends in part on computational complexity and subpopulation definition.

RLCF is designed to address these limitations through dynamic authority scoring, uncertainty-preserving aggregation, auditable governance and systematic Devil's Advocate assignments intended to encourage critical evaluation. Their effectiveness depends on implementation, validation and the quality of feedback. RLCF emerges as a convergent synthesis addressing documented limitations through novel architectural innovations grounded in social science epistemology.

## 3. Mathematical framework

### 3.1 Four constitutional pillars

The RLCF framework operationalizes four constitutional principles through mathematically grounded mechanisms designed to address each documented RLHF limitation while preserving the epistemological requirements of social science inquiry.

### 3.1.1 Pillar I: dynamic authority scoring

Authority is earned through demonstrated competence, not credentials alone. Unlike RLHF's static annotator panels, RLCF implements dynamic authority that continuously adapts based on peer-validated performance.

<!-- formula:rlcf-authority -->
$$
A_u(t) = \alpha \cdot B_u + \beta \cdot T_u(t-1) + \gamma \cdot P_u(t)
$$

where:

$A_u(t)$ = authority score for user $u$ at time $t$

$B_u$ = baseline credentials (education, experience, publications);

$T_u(t-1)$ = track record score

<!-- formula:rlcf-track-record -->
$$
T_u(t) = \lambda \cdot T_u(t-1) + (1-\lambda) \cdot Q_u(t)
$$
(record score at a given time with exponential smoothing, $\lambda = 0.95$)

<!-- formula:rlcf-quality -->
$$
Q_u(t) = \frac{1}{4}\sum_{k=1}^{4} q_k(t)
$$
(quality metrics: peer validation, accuracy, consistency, helpfulness)

$P_u(t)$ = recent performance (last 10 evaluations);

Range: $A_u(t) \in [0,1]$ if $B_u, T_u, P_u \in [0,1]$

Default weights: $\alpha = 0.3$, $\beta = 0.5$, $\gamma = 0.2$.

This formulation creates a meritocratic ecosystem where influence continuously reflects demonstrated competence and peer validation rather than static credentials, directly addressing RLHF's annotator bias problem.

### 3.1.2 Pillar II: uncertainty-preserving aggregation

Disagreement among experts is information, not noise. Multiple valid interpretations coexist in output when expert disagreement exceeds threshold.

Disagreement Quantification (Normalized Shannon Entropy):

<!-- formula:rlcf-entropy -->
$$
\delta = \frac{H(\rho)}{\log_2 |P|}
$$

where:

- $\delta$ = disagreement score;
- $H(\rho) = -\sum_{p \in P} \rho(p)\log_2 \rho(p)$ (Shannon Entropy);
- $P$ = set of distinct expert positions;
- $\rho(p)$ = authority-weighted probability of position $p$.

Range: $\delta \in [0,1]$ for at least two positions with a well-defined probability distribution, taking $0\log_2 0=0$. For a single position with positive authority mass, define disagreement as zero. If there is no positive authority mass, $\rho$ is undefined and neither branch of the decision rule applies.

Decision rule:

if $\delta > \tau$ (empiric threshold = 0.4): preserve alternative positions with structured uncertainty information;

if $\delta \le \tau$: provide consensus response with confidence calibration.

This mechanism directly addresses RLHF's epistemological collapse by maintaining legitimate theoretical pluralism.

### 3.1.3 Pillar III: constitutional governance.

All validation steps are auditable and reproducible. Bias detection is integral, not peripheral. Six-dimensional bias detection is being tested as a starting point:

<!-- formula:rlcf-bias -->
$$
B_{\mathrm{total}} = \sqrt{\sum_{i=1}^{6} b_i^2}
$$

where:

- $b_1$ = demographic correlation $\in [0,1]$
- $b_2$ = professional clustering $\in [0,1]$
- $b_3$ = temporal drift $\in [0,1]$
- $b_4$ = geographic concentration $\in [0,1]$
- $b_5$ = confirmation bias $\in [0,1]$
- $b_6$ = anchoring bias $\in [0,1]$

Range: $B_{\mathrm{total}} \in [0, \sqrt{6}] \approx [0, 2.45]$

Constitutional constraints: maximum credential weight $\alpha \le 0.6$ (limits the contribution of credential scores); minimum disagreement threshold $\tau \ge 0.1$ (sets a lower bound on the configured threshold); mandatory bias reporting when $B_{\mathrm{total}} > 0.5$. This framework directly addresses RLHF's opacity problem through algorithmic transparency.

### 3.1.4 Pillar IV: devil's advocate system

Probabilistic assignment is intended to encourage critical evaluation and reduce the risk of groupthink and disciplinary silos; its effect requires empirical testing. Devil’s advocate task allocation:

<!-- formula:rlcf-devils-advocate -->
$$
N_{DA} = \max\left(1, \min\left(\left\lceil p_{DA} \times |E| \right\rceil, N_{max}\right)\right)
$$

where:

- $N_{DA}$ = number of assigned devil’s advocates
- $|E|$ = number of eligible evaluators
- $p_{DA}$ = target
- $N_{max}$ = absolute max to prevent Devil's Advocates from becoming the majority

Probability of selection:

<!-- formula:rlcf-selection-probability -->
$$
P_u = \frac{N_{DA}}{|E|}
$$

The displayed rule applies to a nonempty eligible set and positive cap; when no evaluator is eligible, no assignment is made. The archived implementation floors rather than ceilings the nominal target count. Task-specific critical prompts are intended to challenge dominant interpretations.

### 3.2 Expected outcomes and evaluation framework

Once implemented, RLCF's effectiveness will be measured through a comprehensive evaluation framework comparing performance against RLHF baselines across four dimensions.

**Enhanced analytical accuracy:** performance measured against established benchmarks in each social science discipline. Expected superior nuanced analysis reflecting empirical complexity and theoretical sophistication. Unlike RLHF optimizing for plausibility, RLCF prioritizes verifiable expertise.

**Superior uncertainty calibration:** stated confidence probabilities compared with observed correctness using Brier scores (mean squared probability error, not correlation). Calibration concerns the agreement between predicted probabilities and observed frequencies. Expected reliable calibration reflecting true epistemological status versus RLHF's false certainty. Explicit modeling of expert disagreement provides honest uncertainty representation.

**Substantial bias reduction:** six-dimensional bias detection framework enabling measurement across ideological, methodological, cultural, and geographical dimensions. Expected significant decreases through transparency and diverse feedback versus RLHF's opacity-enabled bias amplification.

**Preservation of methodological pluralism:** diversity metrics on output distributions and representation of minority theoretical positions. Expected maintenance of legitimate competing paradigms versus RLHF's mathematical elimination of viewpoint diversity.

Comparative studies will employ expert panel validation across disciplines, longitudinal tracking of authority score validity, and comprehensive bias audit studies to rigorously evaluate RLCF's advantages over traditional RLHF approaches.

### 3.3 Theoretical and practical implications

**Theoretical contributions.** RLCF proposes a formal framework motivated by limitations of diverse preference alignment. The mathematical formalization of epistemic pluralism preservation through uncertainty-aware aggregation establishes novel theoretical foundations.
By integrating social science epistemology directly into technical architecture, RLCF demonstrates how AI alignment can respect domain-specific methodological requirements rather than imposing generic optimization frameworks.

**Practical applications.** RLCF is designed to support evidence-based policy making with transparent AI assistance that preserves competing analytical frameworks. Legal reasoning support aims to maintain jurisprudential diversity while providing rigorous validation. Economic analysis would respect theoretical schools’ fundamental differences. Sociological research would maintain paradigm plurality. These applications aim to democratize access to sophisticated analytical tools while maintaining methodological rigor and scientific accountability.

**Ethical considerations.** Transparent governance is intended to expose hidden bias amplification. Democratic oversight through constitutional constraints aims to support accountability. The protection of minority viewpoints and marginalized perspectives motivates formal mechanisms rather than aspirational principles alone; these do not constitute a proven mathematical guarantee of protection. Scientific accountability through auditable processes enables meaningful peer review and critical scrutiny.

## 4. Empirical Evidence

This section presents preliminary empirical evidence supporting RLCF's technical implementation. We emphasize that RLCF is in early-stage development; results should be interpreted as design verification rather than production validation. All experiments were conducted between December 2025 and January 2026. Full access to the repository is available via Github.

### 4.1 Implementation verification

The archived implementation contains the authority-weighted score and exponential track-record update, with configurable weights; normalized Shannon entropy of weighted positions with guards for empty and single-position distributions; and a Euclidean aggregate of six bias dimensions. The allocation rule for Devil's Advocate assignments is described in Section 3.1.4. The following two illustrative code snippets express the mathematical rules; they are not verbatim implementation excerpts.

#### **Dynamic Authority Score Implementation (illustrative):**

<pre><code>def authority_score(base, track, recent_performance):
    # A_u(t) = α·B_u + β·T_u(t-1) + γ·P_u(t)
    ALPHA, BETA, GAMMA = 0.3, 0.5, 0.2
    return ALPHA * base + BETA * track + GAMMA * recent_performance</code></pre>

#### **Shannon Entropy Implementation (illustrative):**

<pre><code>import math

def calculate_entropy(position_distribution):
    # δ = H(ρ)/log|P|; assume normalized non-negative probabilities
    probs = [p for p in position_distribution.values() if p &gt; 0]
    if not probs:
        raise ValueError("No positive probability mass")
    if len(position_distribution) == 1:
        return 0.0
    H = -sum(p * math.log(p) for p in probs)
    return H / math.log(len(position_distribution))</code></pre>

Relevant source files in the experimental codebase are [authority.py](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/merlt/rlcf/authority.py), [aggregation.py](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/merlt/rlcf/aggregation.py), [bias_detection.py](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/merlt/rlcf/bias_detection.py) and [devils_advocate.py](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/merlt/rlcf/devils_advocate.py).

### 4.2 Algorithmic design verification

A core hypothesis of RLCF is that authority-weighted aggregation can outperform uniform averaging when evaluator accuracy correlates sufficiently with authority. Prior studies motivate this hypothesis but use different tasks and metrics:

- **Welinder et al. (2010)** model annotator competence, expertise and bias to improve ground-truth classification in image annotation.
- **Prelec et al. (2017)** propose selecting answers whose observed popularity exceeds respondents' expectations, addressing the single-question crowd-wisdom problem.
- **Budescu & Chen (2015)** investigate contribution-weighted aggregation in forecasting, with additional tests on economic forecasts.
- **Kahneman & Klein (2009)** describe conditions under which intuitive expertise can develop, including environmental predictability and opportunities for learning.

We conducted a controlled synthetic simulation to verify the weighted aggregation rule, statistical differences in its outputs and the magnitude of the effect under an assumed authority-accuracy relationship. The archived simulation used a fixed synthetic population of 100 users across 30 trials of 100 tasks each, with 5–20 raters sampled without replacement per task and ground-truth ratings drawn uniformly from [1,5]. The random seed was 42. A Pareto draw with shape 1.3 was transformed to authority a = x/(x + 1). Feedback was generated by adding zero-mean Gaussian noise with standard deviation 1.5 × (1 − 0.95a) to the ground truth and clipping ratings to [1,5]. This specified authority-accuracy relationship is an assumption of the simulation, not an empirically estimated relationship for legal professionals.

#### **4.2.1 Verification results**

**Table 1.** Design Verification Results

| **Metric** | **RLCF** | **Uniform Avg** | **Difference** |
| --- | --- | --- | --- |
| Mean Absolute Error | 0.1286 | 0.1393 | -7.67% |
| 95% CI | [0.1243, 0.1330] | [0.1348, 0.1437] | Non-overlapping |
| Cohen's d | 0.900 | - | Large effect |
| Win rate (N=30) | 100% | 0% | Consistent |

<figure class="figure-box">
<img class="paper-figure-image" src="figures/rlcf-ab-simulation.png" alt="Thirty simulated A/B trials: RLCF mean MAE about 0.129, uniform baseline mean MAE about 0.139, mean trial-wise improvement 7.67%, pooled Cohen's d 0.900.">
<figcaption class="figure-caption">Figure 1. Algorithmic Verification Results</figcaption>
</figure>

The mean trial-wise relative improvement was 7.67%. Differences in task designs and outcome metrics preclude a direct quantitative comparison. The non-overlapping confidence intervals, pooled Cohen’s d of 0.900 and 30/30 wins support implementation-level verification in this synthetic scenario.

### 4.3 Bias detection demonstration

The bias detection demonstration used 30 generated profiles and 50 simulated feedback records from 25 distinct profiles, examining six heuristic dimensions. It is a standalone synthetic demonstration, not a test of the production bias detector, whose dimension definitions differ. It does not establish field performance.

**Table 2.** Six-Dimensional Bias Detection Results

| **Dimension** | **Score** | **Illustrative threshold** | **Status** | **Note** |
| --- | --- | --- | --- | --- |
| Demographic (demo heuristic) | 0.489 | 0.50 | Borderline | Within-group position dispersion |
| Professional | 0.220 | 0.25 | OK | HHI=0.376; 54% lawyer feedbacks |
| Temporal | 0.080 | 0.15 | OK | Low drift |
| Geographic | 0.133 | 0.20 | OK | HHI=0.350 |
| Confirmation | 0.000 | 0.15 | OK | 7/25 repeats, below uniform reference |
| Anchoring | 0.033 | 0.10 | OK | Minimal |
| B_total | 0.559 | 0.50 (reporting) | MEDIUM | Monitor |

B_total is the square root of the sum of the six squared dimension scores. The demonstration classifies B_total ≤ 0.50 as low, 0.50 < B_total ≤ 1.00 as medium, and B_total > 1.00 as high. B_total = 0.559 is classified as medium; mandatory reporting applies above 0.50. The dimension-specific thresholds are illustrative. Source: [synthetic demonstration](https://github.com/ALI-Society/IT-ALI-System/tree/28a261ac460a4e36a5cad8e995ad62e79a14661a/empirical-evidence/rlcf/bias-detection-demo).

<figure class="figure-box">
<img class="paper-figure-image" src="figures/rlcf-bias-detection.png" alt="Radar chart showing six bias dimensions and their thresholds for 50 synthetic feedbacks, total score 0.559, medium.">
<figcaption class="figure-caption">Figure 2. Bias Detection Radar - Proactive identification of community composition issues</figcaption>
</figure>

### 4.4 Current limitations

**1. Field validation pending:** the examined synthetic scenarios verify specific computations; real-world performance with legal professionals requires independent field studies.

**2. Sample size:** the separate EXP-021 learning-loop experiment reports 10 baseline and 10 post-training queries. Expansion to N≥100 is planned for robust longitudinal claims.

**3. Domain transfer:** literature benchmarks derive from crowdsourcing and forecasting domains. Legal evaluation may exhibit different expertise-accuracy correlations.

## 5. Conclusions

RLCF represents a necessary evolution in AI alignment methodology. By respecting methodological pluralism inherent in social scientific inquiry while maintaining rigorous validation standards, it establishes foundations for sustainable AI ecosystems in social sciences. This research opens new
frontiers for interdisciplinary collaboration, evidence-based policy making, and democratized access to sophisticated analytical tools—advancing human understanding of society while preserving the epistemic diversity essential to social science knowledge production.

The proliferation of AI in high-stakes social domains demands alignment frameworks that honor rather than violate the epistemological commitments of these fields. RLCF demonstrates that such frameworks are not only conceptually possible but mathematically formalizable and practically implementable. As AI capabilities continue advancing, the question is no longer whether we can build powerful systems, but whether we can build systems that preserve the methodological rigor, theoretical pluralism, and democratic accountability essential to human flourishing in complex societies.

## References

1. Abiri, G. (2025). Public constitutional AI. Georgia Law Review, 59(2), 601–670. https://digitalcommons.law.uga.edu/glr/vol59/iss2/5/
2. Allega, D. (2025). The Artificial Legal Intelligence Society (ALIS) as an open, multi-sided platform for law-as-computation. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 136–138). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=135
3. Allega, D., & Puzio, G. (2025a). The knowledge commoditization paradox (KCP): Theoretical and practical challenges of AI-driven value extraction in information-intensive organizations. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 66–68). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=66
4. Allega, D., & Puzio, G. (2025b). MERL-T: A multi-expert architecture for trustworthy artificial legal intelligence. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 170–171). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=167
5. Allega, D., & Puzio, G. (2025c). Reinforcement learning from community feedback (RLCF): A novel framework for artificial intelligence in social science domains. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 92–94). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=91
6. Allega, D., Puzio, G., & Rizzo, G. (2026). *MERL-T* (0.1 alpha) [Software]. GitHub. Dedicated repository: https://github.com/ALI-Society/MERL-T. Integrated implementation: https://github.com/ALI-Society/IT-ALI-System/tree/main/merlt. The full empirical traces can be found at https://github.com/ALI-Society/IT-ALI-System/tree/main/empirical-evidence/merlt
7. Allega, D., Puzio, G., & Rizzo, G. (2026). *RLCF* (0.1 alpha) [Software]. GitHub. Dedicated repository: https://github.com/ALI-Society/RLCF. Integrated implementation: https://github.com/ALI-Society/IT-ALI-System/tree/main/merlt/merlt/rlcf. The full empirical traces can be found at https://github.com/ALI-Society/IT-ALI-System/tree/main/empirical-evidence/rlcf
8. Bai, Y., Kadavath, S., Kundu, S., Askell, A., Kernion, J., Jones, A., Chen, A., Goldie, A., Mirhoseini, A., McKinnon, C., et al. (2022). Constitutional AI: Harmlessness from AI feedback. arXiv preprint arXiv:2212.08073. https://arxiv.org/abs/2212.08073
9. Bakker, M., Chadwick, M., Sheahan, H., Tessler, M., Campbell-Gillingham, L., Balaguer, J., McAleese, N., Glaese, A., Aslanides, J., Botvinick, M., & Summerfield, C. (2022). Fine-tuning language models to find agreement among humans with diverse preferences. In Advances in Neural Information Processing Systems, 35 (NeurIPS 2022). https://arxiv.org/abs/2211.15006
10. Budescu, D. V., & Chen, E. (2015). Identifying expertise to extract the wisdom of crowds. Management Science, 61(2), 267–280. https://doi.org/10.1287/mnsc.2014.1909
11. Casper, S., Davies, X., Shi, C., Gilbert, T. K., Scheurer, J., Rando, J., Freedman, R., Korbak, T., Lindner, D., Freire, P., Wang, T., Marks, S., Segerie, C.-R., Carroll, M., Peng, A., Christoffersen, P., Damani, M., Slocum, S., Anwar, U., ... Hadfield-Menell, D. (2023). Open problems and fundamental limitations of reinforcement learning from human feedback. arXiv preprint arXiv:2307.15217. https://arxiv.org/abs/2307.15217
12. Chakraborty, S., Qiu, J., Yuan, H., Koppel, A., Manocha, D., Huang, F., Bedi, A., & Wang, M. (2024). MaxMin-RLHF: Alignment with diverse human preferences. In Proceedings of the 41st International Conference on Machine Learning (PMLR 235, pp. 6116–6135). https://proceedings.mlr.press/v235/chakraborty24b.html https://arxiv.org/abs/2402.08925
13. Christiano, P., Leike, J., Brown, T., Martic, M., Legg, S., & Amodei, D. (2017). Deep reinforcement learning from human preferences. In Advances in Neural Information Processing Systems, 30 (NIPS 2017) (pp. 4299–4307). https://proceedings.neurips.cc/paper_files/paper/2017/hash/d5e2c0adad503c91f91df240d0cd4e49-Abstract.html
14. Geva, M., Goldberg, Y., & Berant, J. (2019). Are we modeling the task or the annotator? An investigation of annotator bias in natural language understanding datasets. In proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP) (pp. 1161–1166). https://doi.org/10.18653/v1/D19-1107
15. Huang, S., Siddarth, D., Lovitt, L., Liao, T. I., Durmus, E., Tamkin, A., & Ganguli, D. (2024). Collective constitutional AI: Aligning a language model with public input. Proceedings of the 2024 ACM Conference on Fairness, Accountability, and Transparency, 1395–1417. https://doi.org/10.1145/3630106.3658979
16. Kahneman, D., & Klein, G. (2009). Conditions for intuitive expertise: A failure to disagree. American Psychologist, 64(6), 515–526. https://doi.org/10.1037/a0016755
17. Lee, H., Phatale, S., Mansoor, H., Mesnard, T., Ferret, J., Lu, K. R., Bishop, C., Hall, E., Carbune, V., Rastogi, A., & Prakash, S. (2024). RLAIF vs. RLHF: Scaling reinforcement learning from human feedback with AI feedback. In Proceedings of the 41st International Conference on Machine Learning (PMLR 235, pp. 26874–26901). https://proceedings.mlr.press/v235/lee24t.html https://arxiv.org/abs/2309.00267
18. Ouyang, L., Wu, J., Jiang, X., Almeida, D., Wainwright, C. L., Mishkin, P., Zhang, C., Agarwal, S., Slama, K., Ray, A., et al. (2022). Training language models to follow instructions with human feedback. Advances in Neural Information Processing Systems, 35, 27730–27744. https://arxiv.org/abs/2203.02155
19. Prelec, D., Seung, H. S., & McCoy, J. (2017). A solution to the single-question crowd wisdom problem. Nature, 541, 532–535. https://doi.org/10.1038/nature21054
20. Sorensen, T., Moore, J., Fisher, J., Gordon, M. L., Mireshghallah, N., Rytting, C. M., Ye, A., Jiang, L., Lu, X., Dziri, N., Althoff, T., & Choi, Y. (2024). Position: A roadmap to pluralistic alignment. In Proceedings of the 41st International Conference on Machine Learning (PMLR 235, pp. 46280–46302). https://proceedings.mlr.press/v235/sorensen24a.html https://arxiv.org/abs/2402.05070
21. Stiennon, N., Ouyang, L., Wu, J., Ziegler, D. M., Lowe, R., Voss, C., Radford, A., Amodei, D., & Christiano, P. (2020). Learning to summarize from human feedback. In Advances in Neural Information Processing Systems, 33 (NeurIPS 2020) (pp. 3008–3021). https://arxiv.org/abs/2009.01325
22. Wang, H., Xiong, W., Xie, T., Zhao, H., & Zhang, T. (2024). Interpretable preferences via multi-objective reward modeling and mixture-of-experts. In Findings of the Association for Computational Linguistics: EMNLP 2024 (pp. 10582–10592). https://aclanthology.org/2024.findings-emnlp.620/ https://arxiv.org/abs/2406.12845
23. Welinder, P., Branson, S., Perona, P., & Belongie, S. J. (2010). The multidimensional wisdom of crowds. Advances in Neural Information Processing Systems, 23, 2424–2432. https://proceedings.neurips.cc/paper_files/paper/2010/hash/0f9cafd014db7a619ddb4276af0d692c-Abstract.html
24. Xiao, J., Li, Z., Xie, X., Getzen, E., Fang, C., Long, Q., & Su, W. J. (2024). On the algorithmic bias of aligning large language models with RLHF: Preference collapse and matching regularization. arXiv preprint arXiv:2405.16455. https://arxiv.org/abs/2405.16455
25. Yu, T., Yao, Y., Zhang, H., He, T., Han, Y., Cui, G., Hu, J., Liu, Z., Zheng, H.-T., Sun, M., & Chua, T.S. (2024). RLHF-V: Towards trustworthy MLLMs via behavior alignment from fine-grained correctional human feedback. In Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR 2024).https://arxiv.org/abs/2312.00849
