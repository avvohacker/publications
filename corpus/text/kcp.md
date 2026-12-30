## 1. Introduction

The transformation of organizational knowledge into machine-readable formats represents one of the most significant challenges facing information-intensive organizations in the digital era. As artificial intelligence systems increasingly mediate knowledge production, distribution, and consumption processes, organizations confront a fundamental paradox: the imperative to commoditize knowledge for computational processing simultaneously undermines the contextual richness that gives knowledge its organizational value (Arrow, 1962; Nonaka & Takeuchi, 1995; Zuboff, 2019). This paper examines the theoretical foundations and practical manifestations of this paradox, analyzing how the process of semantic vectorization — the conversion of textual knowledge into mathematical representations — creates recursive challenges across technical, economic, and organizational dimensions.

The urgency of understanding these challenges has intensified with the rapid deployment of large language models and semantic search technologies in professional contexts. Organizations increasingly rely on vector embeddings to enable semantic similarity search, automated knowledge retrieval, and AI-
mediated decision support (Devlin et al., 2019; Vaswani et al., 2017). However, the transformation of nuanced professional knowledge into vector representations introduces what we identify as semantic entropy — the progressive loss of contextual information through successive layers of computational abstraction. This entropy manifests not merely as technical inefficiency but as a fundamental epistemological transformation that alters how organizations create, validate, and exchange knowledge.

Our analysis reveals that the commoditization of knowledge through AI systems challenges core assumptions about information economics established by Arrow (1962) and extended by Stiglitz (2000). While digital information exhibits near-zero marginal costs of reproduction, the creation of high-quality vector embeddings requires substantial domain expertise, computational resources, and iterative refinement. This creates a paradox where the economic efficiency promised by digital distribution conflicts with the investment required for semantic fidelity. Organizations must navigate between two undesirable extremes: oversimplified representations that fail to capture domain complexity, or elaborate encoding schemes that reintroduce the transaction costs that digitalization was meant to eliminate (Allega & Puzio, 2025a).

This paper makes three contributions to the growing literature on AI implementation in knowledge-intensive organizations. First, we formalize the concept of semantic entropy as a measurable degradation function, moving beyond metaphorical usage to a theoretically grounded construct with empirical indicators. Second, we provide preliminary empirical evidence for the paradox’s manifestation by analyzing performance data from an Artificial Legal Intelligence (ALI) system (Allega, Puzio & Rizzo, 2026) that investigates the proposed abstraction gradient and its limitations. Third, we connect the paradox to architectural responses — specifically, platform designs that separate open knowledge commons from proprietary application layers (Allega, 2025) and community-based alignment mechanisms that preserve epistemic plurality (Allega & Puzio, 2025c) — showing how these constitute navigational rather than eliminative strategies for managing the tensions we identify.

## 2. Literature Review

This literature review synthesizes three primary bodies of research that have evolved independently but now intersect in the context of computational knowledge management: the philosophical and organizational foundations of knowledge commoditization, the economic dimensions of information markets under conditions of extreme granularization, and the organizational implications of AI-mediated knowledge systems. Each domain contributes essential insights while revealing gaps that emerge at their intersection.

The existing literature, while extensive in each domain, has yet to fully address the emergent properties that arise when knowledge simultaneously exists as human expertise, organizational asset, and computational resource. Traditional frameworks developed for physical goods or even digital products prove inadequate when applied to knowledge that can be infinitely decomposed yet loses value through decomposition. This review traces the evolution of thinking in each domain while identifying the theoretical innovations required to understand knowledge commoditization as a unified phenomenon rather than a collection of separate technical, economic, and organizational challenges.

### 2.1. Theoretical Foundations of Knowledge Commoditization

The commoditization of knowledge has been a central concern in organizational theory since Polanyi’s (1966) distinction between tacit and explicit knowledge. Nonaka and Takeuchi (1995) extended this framework through their SECI model, proposing that knowledge creation occurs through conversion between tacit and explicit forms. However, the introduction of AI-mediated knowledge processing introduces a third category: computational knowledge, which exists as mathematical representations that are neither fully tacit nor traditionally explicit. This computational form challenges existing frameworks by introducing what Floridi (2011) terms "semantic information" — structured data endowed with meaning through algorithmic interpretation rather than human understanding.

Recent advances in natural language processing have enabled the transformation of textual knowledge into high-dimensional vector spaces where semantic similarity can be computed mathematically (Mikolov et al., 2013; Pennington et al., 2014). These word embedding techniques evolved through
transformer architectures (Vaswani et al., 2017) and contextualized representations (Devlin et al., 2019), promise to capture semantic relationships that traditional keyword-based systems miss. However, Bender and Koller (2020) argue that these representations lack true understanding, operating instead through statistical correlations that may not preserve causal or logical relationships essential to professional knowledge.

The legal domain provides a particularly instructive case study for knowledge commoditization. Hart (1961) distinguishes primary and secondary rules; the role of principles is central to Dworkin’s critique of rule-based accounts of law (Dworkin, 1986). Dworkin (1986) further argued that law operates as an interpretive enterprise where legal propositions derive truth conditions from constructive interpretation of legal practice as a whole. Alexy’s (2002) theory formalizes rational discourse rules distinguishing valid from invalid legal arguments. These theoretical foundations establish that competent legal reasoning requires navigating between abstraction levels through multiple interpretive methodologies — a structure that, as Hildebrandt (2018) argues in analyzing law as computation, generic vectorization processes are ill-equipped to preserve (Allega & Puzio, 2025b).

### 2.2. Economic Dimensions of Information Markets

The economics of information markets has been extensively studied since Arrow’s (1962) seminal work identifying the fundamental paradox of information goods: buyers cannot assess value without consuming the information, but once consumed, they have no incentive to pay. Shapiro and Varian (1999) extended this analysis to digital markets, emphasizing network effects and lock-in dynamics. However, the granularization of knowledge into vector embeddings introduces new complexities. Unlike traditional information goods sold as complete products, vectorized knowledge enables micropayment models where organizations charge for individual semantic queries (Brynjolfsson et al., 2019).

Platform economics scholarship identifies several power-concentrating mechanisms relevant to knowledge markets. Srnicek (2017) documents how platforms extract value through control of essential infrastructure, while Parker et al. (2016) analyze network effects creating winner-take-all dynamics. Varoufakis (2023) extends this analysis through the techno-feudalism thesis, arguing that digital platforms create forms of economic extraction paralleling feudal rent-seeking more closely than market competition. These dynamics are particularly pronounced in knowledge-intensive sectors where the infrastructure required to deliver AI capabilities — computational resources, training data, domain expertise, and regulatory approval — creates dependencies that may relocate rather than eliminate concentrations of power (Pasquale, 2015; Allega, 2025).

Zuboff’s (2019) analysis of surveillance capitalism adds a further dimension: platforms extract behavioral data and transform it into prediction products. For knowledge-intensive organizations, this means that the process of commoditizing knowledge for AI systems simultaneously generates behavioral surplus — patterns of knowledge use, query structures, and reasoning pathways — that platform operators can harvest independently of the knowledge itself. The economic implications extend beyond the pricing of knowledge to the pricing of knowledge-use patterns, creating layered extraction dynamics that existing information economics frameworks struggle to address.

### 2.3. Organizational Implications and Resistance

The organizational implications of knowledge commoditization extend beyond technical implementation to fundamental questions of professional identity and power structures. Susskind and Susskind (2015) argue that AI-mediated knowledge systems challenge the "grand bargain" of professionalism, where expertise monopolies justified premium pricing. The decomposition of professional knowledge into queryable vectors threatens established hierarchies based on information asymmetry (Abbott, 1988). Knowledge workers resist commoditization not merely from economic self-interest but from concerns about the decontextualization of expertise and loss of interpretative authority (Pachidi et al., 2021).

The alignment of AI systems with domain-specific epistemic requirements presents a distinct organizational challenge. Traditional alignment methodologies, particularly Reinforcement Learning from Human Feedback (RLHF), can pose risks of subjective biases, limited methodological transparency and loss of legitimate disagreement (Allega & Puzio, 2025c). When AI systems serving knowledge workers aggregate preferences into a single reward signal, they risk obscuring the methodological pluralism — competing interpretive frameworks, legitimate professional disagreement, domain-specific reasoning standards — that constitutes the epistemic richness of professional knowledge. Chakraborty et al. (2024) establish a limitation under specified assumptions and propose MaxMin-RLHF; the result does not establish that all preference-alignment methods necessarily eliminate diversity. This motivates the structural challenge identified here.

## 3. Theoretical Framework

We propose a multidimensional framework for understanding the knowledge commoditization paradox that integrates technical, economic, and organizational perspectives. The framework’s central claim is that the three dimensions are not independent problems amenable to separate solutions but recursively entangled challenges where interventions in one dimension systematically generate complications in the others.

### 3.1. Semantic Entropy

At the technical level, the paradox manifests through what we term semantic entropy: the progressive degradation of contextual information through successive layers of computational abstraction. While the concept of information loss in knowledge transformation is well-established in organizational theory (Nonaka & Takeuchi, 1995), we formalize semantic entropy as a measurable construct operating through three distinct mechanisms.

The first mechanism is dimensional reduction: the compression of potentially infinite semantic space into finite-dimensional vectors. Fixed-dimensionality embeddings can discard information, and we hypothesize that the discarded information is not random — it is systematically biased toward context-dependent, relational, and pragmatic dimensions that often constitute the most valuable aspects of professional knowledge. The second mechanism is decontextualization: the stripping of situational cues, institutional context, and pragmatic intent that give knowledge its actionable character. A legal provision, for instance, carries meaning not merely through its text but through its position in a normative hierarchy, its interpretive history, and its relationship to constitutional principles — information that standard vectorization processes are not designed to preserve (Allega & Puzio, 2025b). The third mechanism is homogenization: the standardization required for computational processing, which flattens the heterogeneous epistemic status of different knowledge types (established fact, contested interpretation, emerging hypothesis) into uniform vector representations.

We represent semantic entropy formally. Let K represent a knowledge artifact with full contextual embedding and let V(K) represent its vector representation after computational processing. The semantic entropy function S measures information loss:

<!-- formula:kcp-semantic-entropy -->
$$
S(K, V(K)) = H(K) - I(K; V(K))
$$

where K is a discrete random variable over contextualized artifacts, H(K) denotes its Shannon entropy and I(K; V(K)) is mutual information preserved through vectorization. S equals conditional entropy H(K | V(K)). The paradox’s proposed nonlinear relation with abstractness is a hypothesis: concrete, well-defined knowledge artifacts (specific rules, factual determinations) may preserve more information through vectorization than abstract, context-dependent artifacts (principles, interpretive frameworks, professional judgment). This predicts a systematic bias where vectorization performs well precisely on the knowledge that is least distinctively professional and performs worst on the knowledge that most resists commoditization.

### 3.2. The Recursive Complexity Pattern

The knowledge commoditization paradox exhibits a distinctive recursive structure that distinguishes it from more tractable implementation challenges. Technical solutions to semantic entropy generate economic problems: more sophisticated embedding schemes require greater computational resources, specialized domain expertise for training and validation, and continuous updating, all of which increase costs and create dependencies on specialized providers. These economic pressures generate organizational tensions: the need for external technical expertise challenges professional autonomy; the cost of maintaining high-quality representations creates incentives for simplification that professionals resist; and the concentration of embedding infrastructure in platform providers reproduces the power asymmetries that digitalization was meant to reduce (Allega, 2025). Organizational adaptations — such as developing in-house capabilities, establishing quality standards, or creating governance frameworks for knowledge systems — in turn reveal new technical requirements: domain-specific fine-tuning, custom evaluation metrics, and governance-aware architectures that standard AI infrastructure does not provide.

<div class="figure-box">
<p style="font-family:var(--font-ui);font-size:0.88rem;text-align:center;color:var(--navy)">
        [Technical Challenges] → [Economic Problems] → [Organizational Tensions] → [New Technical Requirements] ↺
      </p>
<div class="figure-caption">Figure 1. Recursive Complexity in Knowledge Commoditization.</div>
</div>

This recursive pattern has practical implications: it suggests that linear implementation strategies — solve the technical problem first, then address economics, then manage organizational change — are fundamentally inadequate for the systemic nature of knowledge commoditization. Any solution strategy that treats one dimension in isolation will be destabilized by feedback effects from the others.

### 3.3. Knowledge Representation Paradigms Compared

To clarify the trade-offs at stake, we present a comparative taxonomy of knowledge representation paradigms, extending the analysis from our initial formulation (Allega & Puzio, 2025a) with additional categories that reflect the architectural innovations of our companion papers.

**Table 1.** Comparison of Knowledge Representation Paradigms

| **Dimension** | **Traditional**<br>**Text** | **Database**<br>**Records** | **Vector**<br>**Embeddings** | **Knowledge**<br>**Graph** | **Hybrid KG +**<br>**Vectors** |
| --- | --- | --- | --- | --- | --- |
| Semantic<br>Richness | High | Low | Medium | High | High |
| Computational<br>Access | Poor | Excellent | Good | Good | Excellent |
| Context<br>Preservation | Excellent | Poor | Variable | High | High |
| Structural<br>Fidelity | Implicit | Schema-bound | Absent | Explicit | Explicit |
| Scalability | Low | High | High | Medium | Medium-High |
| Epistemic<br>Transparency | High | Low | Absent | High | High |
| Economic<br>Model | Product Sale | Subscription | Pay-per-Query | Commons /<br>Curation | Hybrid Layers |

*Source: Authors’ analysis. The fifth column reflects the hybrid architecture proposed by Allega & Puzio (2025b) and Allega (2025).*

The addition of these columns is motivated by our companion work on ALI architectures (Allega & Puzio, 2025b), which proposes that explicit graph structures encoding typed relationships between knowledge entities may partially compensate for semantic entropy introduced by vectorization. Section 4 explores the hypothesis that hybrid approaches perform well on concrete, well-structured knowledge but degrade on abstract, context-dependent knowledge.

### 3.4. The Selective Opacity Dilemma

The economic dimension of the paradox reveals pricing challenges unique to granular knowledge markets. Traditional competitive advantage theory assumes that valuable knowledge can be protected through secrecy or legal mechanisms (Barney, 1991), while information goods exhibit network effects where value increases with user adoption (Katz & Shapiro, 1985). However, vectorized knowledge exhibits what we term anti-network effects: excessive queries against a knowledge base may reveal the underlying knowledge structure, enabling reverse engineering that undermines value. Organizations must balance accessibility against protection, creating what we term selective opacity — strategically limiting query depth to prevent knowledge extraction while maintaining service utility. Managing this risk may draw on differential privacy techniques (Dwork & Roth, 2014), though their application to semantic knowledge markets remains underexplored.

This dilemma mirrors the broader tension Allega (2025) identifies as selective permeability in the context of legal AI platforms: the strategic control of access points that determines who can participate in knowledge-as-computation and on what terms. The platform architecture proposed by Allega (2025) addresses this through layered access: a maximally open Commons Layer providing foundational ontologies and schemas as non-rival public goods, with progressively controlled upper layers implementing authentication, rate limiting, and policy-based routing. This separation does not resolve the selective opacity dilemma but makes its trade-offs explicit and subject to governance.

## 4. Empirical Manifestations of the Paradox

The knowledge commoditization paradox, as theorized in Section 3, predicts specific observable patterns when organizations attempt to build AI systems over domain-specific knowledge. In this section, we analyze empirical data from the MERL-T ALI system (Allega, Puzio & Rizzo, 2026) and the RLCF alignment framework (Allega & Puzio, 2025c), both currently in early implementation phases, to explore patterns relevant to the theoretical predictions. The results are preliminary indicators, not a demonstration of the paradox as a universal phenomenon or validation of the systems themselves.

### 4.1. Semantic Entropy Along the Abstraction Gradient

Our formalization of semantic entropy (Section 3.1) predicts that vectorization-based retrieval should perform well on concrete, well-defined knowledge artifacts and degrade as abstraction increases. The MERL-T system provides preliminary data relevant to this prediction. EXP-016 evaluated 30 Italian legal queries in three categories. Table 2 reports graded relevance at five retrieved items.

**Table 2.** Semantic Retrieval by Query Category (EXP-016)

| **Query type** | **Queries** | **Mean relevance@5 (0–3)** | **Queries with score ≥2 in top 5** |
| --- | ---: | ---: | ---: |
| Legal institution | 10 | 1.64 | 100% |
| Concept | 10 | 1.02 | 90% |
| Definition | 10 | 1.28 | 100% |

*Source: [EXP-016](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/docs/experiments/EXP-016_semantic_benchmark/results.json); see also Allega, Puzio & Rizzo (2026), Table 4.*

Concept queries have lower mean relevance than institution queries in this benchmark. Abstract concepts like “good faith” (buona fede) are distributed across multiple articles, doctrines and interpretive traditions. Their information content H(K) includes normative hierarchies, doctrinal disagreements, and case-law trajectories. The hypothesis is that vectorization preserves lexical and distributional similarity while losing relational, hierarchical and temporal structure that legal professionals rely on. These retrieval scores are potential empirical indicators, not direct estimates of S or proof of a universal abstraction gradient.

### 4.2. The Maturity Gradient: Foundation vs. Application

The recursive complexity pattern (Section 3.2) predicts that foundational technical components should achieve stability more readily than higher-level components that must integrate across dimensions. The MERL-T implementation data provides evidence consistent with this prediction.

**Table 3.** Component Maturity by System Layer (from Allega, Puzio & Rizzo, 2026)

| **Component** | **Hypotheses**<br>**Tested** | **Passed** | **Success Rate** | **Integration Level** |
| --- | --- | --- | --- | --- |
| Data Ingestion | 10 | 10 | 100% | Single-dimension |
| Knowledge Graph | 4 | 4 | 100% | Single-dimension |
| RAG Retrieval | 15 | 11 | 73% | Cross-dimension |
| Expert Reasoning | 10 | 4 | 40% | Multi-dimension |

*Source: Adapted from Allega, Puzio & Rizzo (2026), Table 8. Integration level classification is our addition.*

The pattern — 100% success at foundational levels, declining to 40% at the expert reasoning level — is consistent with the integration gradient proposed by the paradox. Foundational components (data ingestion, knowledge graph construction) operate within single dimensions of the challenge space and can be addressed with established technical solutions. Higher-level components must bridge dimensions: retrieval must serve both technical accuracy and professional relevance; expert reasoning must integrate knowledge representation with interpretive methodology and contextual judgment. The heterogeneous internal tests do not establish causal maturity or a universal gradient.

### 4.3. The Cost of Epistemic Fidelity

EXP-020 compares an expert system and a baseline LLM for 20 paired queries. Its archived source entries and measured elapsed time give the following descriptive results.

**Table 4.** Expert System vs. Baseline LLM Performance (EXP-020)

| **Metric** | **Expert System** | **Baseline LLM** | **Delta** |
| --- | ---: | ---: | ---: |
| Recorded source entries per response | 7.95 | 5.85 | +35.9% |
| Average Latency | 14,012 ms | 9,940 ms | +41.0% |

*Source: [EXP-020 results](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/docs/experiments/EXP-020_scientific_evaluation/results/experiment_results.json); see also Allega, Puzio & Rizzo (2026), Table 7.*

The evaluation assumes verified expert citations and applies a different baseline check, so it does not establish comparative hallucination reduction or factual accuracy. The higher recorded latency (41%) is consistent with the predicted cost of epistemic fidelity; the separate 57,782 ms four-expert mean cannot be compared directly with the baseline under different query sets. Semantic fidelity is not free. Preserving contextual richness may require computational architectures that multiply processing time, infrastructure cost, and system complexity. The economic implication of the paradox is that organizations pursuing knowledge commoditization through AI may face diminishing returns. Basic digitalization — making documents searchable, extracting structured data — is relatively cheap and scales well. But as organizations attempt to capture more of the contextual richness that constitutes professional knowledge value, costs may escalate non-linearly while the remaining semantic entropy proves increasingly resistant to reduction. The granularization required for computational processing can progressively undermine the contextual coherence that constitutes knowledge value. These are theoretical implications, not a measured cost curve.

### 4.4. The Pluralism Preservation Challenge

The socio-organizational dimension of the paradox predicts that knowledge commoditization will encounter resistance not merely from economic self-interest but from legitimate epistemic concerns about the decontextualization of professional judgment. The RLCF framework (Allega & Puzio, 2025c) and the MERL-T multi-expert architecture provide data addressing this dimension. The MERL-T expert system employs four specialized legal reasoning modules, each grounded in a distinct interpretive methodology. The confidence scores reported by each expert reveal systematic variation.

**Table 5.** Expert Module Confidence by Reasoning Methodology (from Allega, Puzio & Rizzo, 2026)

| **Expert Module** | **Mean**<br>**Confidence** | **Observed range** | **Epistemic Commitment** |
| --- | --- | --- | --- |
| Literal Interpreter | 0.822 | 0.0–1.0 | Legal positivism: text as primary source |
| Systemic-Teleological | 0.811 | 0.0–1.0 | Teleology: purpose and system coherence |
| Principles Balancer | 0.700 | 0.0–0.9 | Constitutional principlism: value hierarchy |
| Precedent Analyst | 0.789 | 0.0–0.9 | Legal realism: jurisprudential practice |

*Source: Adapted from Allega, Puzio & Rizzo (2026), Table 6. Epistemic commitment classification is our addition.*

The Principles Balancer's recorded mean is 0.700 across nine runs (four distinct query texts), including two zeros associated with a parser failure and a failed pipeline run. Its seven remaining scores are all 0.9. The scores are not calibrated accuracy probabilities; this evidence does not establish that lower scores correspond to inherently greater epistemic uncertainty.

This connects to the pluralism preservation challenge identified by Allega & Puzio (2025c). Standard preference aggregation can combine diverse expert outputs into a single response optimized for annotator preference, obscuring methodological diversity that the multi-expert architecture is designed to preserve. Chakraborty et al. (2024) analyze limits of aggregating diverse preferences into a single reward model under specified assumptions. In the knowledge commoditization context, the concern is that commercially scalable consensus may come at the expense of epistemic diversity. The RLCF framework’s uncertainty-preserving aggregation, using normalized Shannon entropy to detect and preserve legitimate disagreement, constitutes a proposed architectural response to this dimension of the paradox (Allega & Puzio, 2025c).

## 5. Architectural Responses to the Paradox

The recursive complexity of the knowledge commoditization paradox suggests that no single intervention can resolve it. The paradox is, in an important sense, structural: it arises from the inherent tension between the contextual richness that constitutes knowledge value and the decontextualization required for computational processing. However, the impossibility of resolution does not imply the impossibility of navigation. In this section, we analyze how specific architectural choices — drawn from our companion work on ALI platform architecture (Allega, 2025), multi-expert reasoning (Allega & Puzio, 2025b), and community-based alignment (Allega & Puzio, 2025c) — constitute design strategies for managing the paradox’s tensions without eliminating them.

### 5.1. Hybrid Architectures: Preserving Epistemic Structure

The empirical evidence in Section 4 suggests that retrieval performance depends on query type and assessment criteria. Hybrid architectures — combining explicit knowledge graphs with vector embeddings — represent an architectural strategy for managing this entropy. The knowledge graph encodes legal relationships as explicit, navigable structures: a labeled directed graph $G=(V,E,\lambda,\tau)$ where $V$ represents entities, $E$ contains directed relationship records, $\lambda$ assigns entity and relationship types, and $\tau$ assigns temporal validity (Allega & Puzio, 2025b). By encoding normative, conceptual, jurisprudential, and doctrinal entities as distinct types with typed relationships between them, the graph preserves the epistemic structure that vectorization collapses. This does not eliminate semantic entropy — the conceptual query performance data in Table 2 suggests that query type can influence retrieval quality. Rather, it shifts the entropy from uncontrolled information loss to managed trade-offs: the graph explicitly represents what is known about knowledge structure, while vectors handle flexible similarity-based retrieval. The combination preserves the epistemic structure that professionals need to assess AI outputs while providing computational access that makes knowledge scalable.

### 5.2. Platform Architecture: Separating Commons from Applications

The economic dimension of the paradox — the tension between the near-zero marginal cost of digital reproduction and the substantial investment required for semantic fidelity — finds an architectural response in the platform model proposed by Allega (2025). The four-layer architecture separates a maximally open Commons Layer (ontologies, citation graphs, argument schemas as non-rival public goods) from an Application Layer where third-party developers add proprietary value through specialized expertise, curated datasets, and professional warranties.

This separation addresses the selective opacity dilemma identified in Section 3.4 by unbundling the components of knowledge commoditization. The foundational semantic infrastructure — the ontological frameworks, typed relationships, and reasoning schemas that structure knowledge — is treated as a common, funded through non-commercial sources and subject to community governance. Proprietary value is captured at the application level through differentiated interpretation, curation, and contextual enrichment that builds on shared foundations. The Service Layer between them implements selective permeability as a governance tool: publicly documented APIs with authenticated access, explainable outputs with provenance tracking, and safety gates implementing data minimization and policy-based routing.

This architecture navigates the paradox’s economic dimension by aligning the cost structure of knowledge commoditization with its value structure. The foundational infrastructure that all participants need — and that exhibits the strongest positive externalities — is funded as a public good. The interpretive enrichment that differentiates professional services — and that requires substantial domain expertise to produce — is funded through market mechanisms. The paradox is not resolved (the tension between openness and protection persists at every layer) but is rendered manageable through explicit architectural separation of concerns.

### 5.3. Community Governance: Preserving Epistemic Plurality

The socio-organizational dimension of the paradox — the resistance of knowledge workers to commoditization processes that decontextualize their expertise — requires governance mechanisms that preserve professional agency within computationally mediated knowledge systems. The RLCF framework (Allega & Puzio, 2025c) provides a formal approach through four integrated mechanisms. Dynamic authority scoring replaces static credential-based gatekeeping with merit-based, continuously validated expertise recognition, creating pathways for influence based on demonstrated competence rather than inherited position. Uncertainty-preserving aggregation, using normalized Shannon entropy to detect and maintain legitimate disagreement, ensures that the system does not force false consensus where professional knowledge genuinely supports divergent readings. Constitutional governance with six-dimensional bias detection provides transparent, auditable processes for quality assurance. The Devil’s Advocate mechanism ensures that dominant views face systematic challenge, operationalizing the principle that knowledge commoditization must preserve the contestability that keeps knowledge productive rather than dogmatic.

These governance mechanisms address the paradox’s socio-organizational dimension by repositioning professionals from passive consumers of AI outputs to active contributors to shared knowledge infrastructure whose development they influence and whose operations they can inspect and contest. This repositioning does not eliminate the tension between professional authority and computational mediation — that tension is, we argue, structural and permanent. But it transforms the terms on which the tension is negotiated, from opaque platform decisions to transparent, community-governed processes.

## 6. Discussion

Our analysis advances the understanding of knowledge commoditization in three ways. First, the formalization of semantic entropy as a measurable construct with empirical indicators moves the discussion beyond metaphorical usage. The MERL-T retrieval data offers an exploratory test of the abstraction-gradient hypothesis; it does not identify semantic entropy independently of the implementation, query set or assessment procedure. This has theoretical implications for information economics: Arrow’s (1962) information paradox must be supplemented by what we term an entropy paradox, where the process of making information computationally accessible systematically degrades precisely those contextual features that make it most valuable in professional practice.

Second, the recursive complexity pattern — where technical solutions generate economic problems, economic innovations create organizational tensions, and organizational adaptations reveal new technical requirements — suggests that knowledge commoditization belongs to a class of problems that resist decomposition into independently solvable sub-problems. This has implications for AI implementation theory: the dominant paradigm of phased implementation, where technical infrastructure precedes economic modeling which precedes organizational change management, may be structurally inadequate for knowledge commoditization challenges.

Third, the companion experiments provide preliminary observations relevant to the proposed framework. Differences in retrieval performance, internal hypothesis results, latency and reported confidence motivate more rigorous controlled research.

### 6.1. Practical Implications

For organizations pursuing knowledge commoditization, our analysis suggests several practical orientations. Organizations should expect, plan for, and architecturally accommodate the abstraction gradient: AI systems will perform well on concrete, well-structured knowledge and will require progressively more elaborate (and expensive) architectures to handle abstract, context-dependent knowledge. This implies that implementation strategies should be calibrated to the abstraction profile of the target knowledge, not to generic benchmarks.
The economic analysis suggests that sustainable knowledge commoditization requires hybrid revenue models combining public-good funding for foundational infrastructure with market mechanisms for differentiated applications. Organizations relying entirely on proprietary models face escalating costs as they pursue deeper semantic fidelity; organizations relying entirely on open models face sustainability challenges. The layered approach — commons at the foundation, commercial differentiation at the application edge — offers a navigable middle path.

The socio-organizational analysis suggests that professional resistance to knowledge commoditization should not be treated as a change management problem to be overcome but as an epistemic signal to be respected. Professionals who resist the decontextualization of their expertise often identify genuine semantic entropy — information loss that the computational system does not detect. Governance mechanisms that give professionals meaningful voice in system development, quality assessment, and output validation are not merely political accommodation but epistemic safeguards.

### 6.2. Limitations and Future Research

This study has significant limitations that define the agenda for future research. The empirical evidence, while consistent with our theoretical predictions, is drawn from a single system (MERL-T) in a single domain (Italian legal AI) with limited sample sizes (30 retrieval queries, nine pipeline runs with four distinct query texts, 20 paired comparison queries). The abstraction-gradient hypothesis requires testing across multiple domains, larger samples, and diverse knowledge types to establish robustness. We acknowledge that the companion systems providing our empirical evidence are themselves in early implementation phases.

The formalization of semantic entropy, while conceptually coherent, requires development of practical measurement instruments. Our current operationalization — retrieval accuracy as a proxy for information preservation — captures only one dimension of semantic fidelity. Future work should develop multidimensional metrics capturing relational, temporal, and pragmatic aspects of semantic preservation.

The architectural responses analyzed in Section 5 are design proposals rather than validated implementations. Whether platform architectures separating commons from applications can achieve economic sustainability, whether community governance mechanisms can scale beyond small communities, and whether hybrid knowledge representations can close the abstraction gap sufficiently for professional practice are empirical questions requiring longitudinal investigation. Cross-jurisdictional extension — adapting the Italian legal system reference point to other legal traditions — presents both challenge and opportunity for testing the paradox’s generality.

## 7. Conclusions

This research has examined the fundamental challenges organizations face when attempting to commoditize knowledge through AI-mediated systems. Our analysis reveals that the knowledge commoditization paradox — the simultaneous necessity and impossibility of reducing complex organizational knowledge to tradable computational representations — cannot be resolved through technical solutions alone. The recursive complexity across technical, economic, and organizational dimensions requires integrated approaches that acknowledge systemic interdependence.

The theoretical contribution of this work lies in formalizing semantic entropy as a proposed degradation function. Semantic entropy is hypothesized to be systematic rather than random information loss: vectorization may preserve more information for concrete, rule-based knowledge than for the contextual, relational, and pragmatic information that constitutes the distinctive value of professional expertise. The empirical observations motivate further testing of this structural hypothesis in an ALI implementation.

The empirical contribution is exploratory evidence of variation in retrieval performance, internal test outcomes, recorded latency and expert confidence. These observations motivate falsifiable hypotheses for controlled future evaluation, rather than establish universal causal patterns.
The practical contribution lies in connecting the paradox to specific architectural responses — hybrid knowledge representations, layered platform architectures, and community-based governance mechanisms — that navigate the paradox’s tensions without claiming to resolve them. These responses recognize that knowledge commoditization is not a problem to be solved but a tension to be managed through deliberate design choices that make trade-offs explicit, contestable, and subject to collective deliberation.

We conclude that successful engagement with the knowledge commoditization paradox requires reconceptualizing knowledge not as a static asset to be digitized but as a dynamic process of meaning creation that resists complete computational capture, necessitating hybrid architectures that balance computational efficiency with semantic preservation. As AI continues to transform knowledge-intensive work, understanding the limits and possibilities of knowledge commoditization becomes essential for both theoretical advancement and practical implementation.

## References

1. Abbott, A. (1988). The system of professions: An essay on the division of expert labor. University of Chicago Press. https://doi.org/10.7208/chicago/9780226189666.001.0001
2. Alexy, R. (2002). A theory of constitutional rights. Oxford University Press. https://opac.mku.ac.ke/cgi-bin/koha/opac-detail.pl?biblionumber=73374
3. Allega, D. (2025). The Artificial Legal Intelligence Society (ALIS) as an open, multi-sided platform for law-as-computation. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 136–138). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=135
4. Allega, D., & Puzio, G. (2025a). The knowledge commoditization paradox (KCP): Theoretical and practical challenges of AI-driven value extraction in information-intensive organizations. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 66–68). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=66
5. Allega, D., & Puzio, G. (2025b). MERL-T: A multi-expert architecture for trustworthy artificial legal intelligence. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 170–171). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=167
6. Allega, D., & Puzio, G. (2025c). Reinforcement learning from community feedback (RLCF): A novel framework for artificial intelligence in social science domains. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 92–94). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=91
7. Allega, D., Puzio, G., & Rizzo, G. (2026). *MERL-T* (0.1 alpha) [Software]. GitHub. Dedicated repository: https://github.com/ALI-Society/MERL-T. Integrated implementation: https://github.com/ALI-Society/IT-ALI-System/tree/main/merlt. The full empirical traces can be found at https://github.com/ALI-Society/IT-ALI-System/tree/main/empirical-evidence/merlt
8. Allega, D., Puzio, G., & Rizzo, G. (2026). MERL-T: A multi-expert architecture for trustworthy artificial legal intelligence. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, M. C. Voica, & M. Nica (Eds.), Proceedings of the 4th International Conference Creativity and Innovation in Digital Economy (pp. 76–83). Petroleum-Gas University of Ploiești Publishing House. ISBN 978-973-719-956-0. https://cide25.upg-elearning.ro/wp-content/uploads/2026/03/2025-CIDE-BOOKv8-final-10.03.2026-corect-ed_FINAL-1.pdf#page=77
9. Allega, D., Puzio, G., & Rizzo, G. (2026). *RLCF* (0.1 alpha) [Software]. GitHub. Dedicated repository: https://github.com/ALI-Society/RLCF. Integrated implementation: https://github.com/ALI-Society/IT-ALI-System/tree/main/merlt/merlt/rlcf. The full empirical traces can be found at https://github.com/ALI-Society/IT-ALI-System/tree/main/empirical-evidence/rlcf
10. Arrow, K. J. (1962). Economic welfare and the allocation of resources for invention. In The rate and direction of inventive activity: Economic and social factors (pp. 609–626). Princeton University Press. https://doi.org/10.1515/9781400879762-024
11. Barney, J. (1991). Firm resources and sustained competitive advantage. Journal of Management, 17(1), 99–120. https://doi.org/10.1177/014920639101700108
12. Bender, E. M., & Koller, A. (2020). Climbing towards NLU: On meaning, form, and understanding in the age of data. In Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (pp. 5185–5198). https://doi.org/10.18653/v1/2020.acl-main.463
13. Brynjolfsson, E., Collis, A., & Eggers, F. (2019). Using massive online choice experiments to measure changes in well-being. Proceedings of the National Academy of Sciences, 116(15), 7250–7255. https://doi.org/10.1073/pnas.1815663116
14. Chakraborty, S., Qiu, J., Yuan, H., Koppel, A., Manocha, D., Huang, F., Bedi, A., & Wang, M. (2024). MaxMin-RLHF: Alignment with diverse human preferences. In Proceedings of the 41st International Conference on Machine Learning (PMLR 235, pp. 6116–6135). https://proceedings.mlr.press/v235/chakraborty24b.html https://arxiv.org/abs/2402.08925
15. Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. In Proceedings of the 2019 Conference of NAACL-HLT (pp. 4171–4186). https://doi.org/10.18653/v1/N19-1423
16. Dwork, C., & Roth, A. (2014). The algorithmic foundations of differential privacy. Foundations and Trends in Theoretical Computer Science, 9(3–4), 211–407. https://doi.org/10.1561/0400000042
17. Dworkin, R. (1986). Law’s empire. Harvard University Press. https://elibrary.african-court.org/Record/2261
18. Floridi, L. (2011). The philosophy of information. Oxford University Press. https://academic.oup.com/book/32518
19. Hart, H. L. A. (1961). The concept of law. Oxford University Press. https://catalogue.bnf.fr/ark%3A/12148/cb330386120
20. Hildebrandt, M. (2018). Law as computation in the era of artificial legal intelligence: Speaking law to the power of statistics. University of Toronto Law Journal, 68(S1), 12–35. https://doi.org/10.3138/utlj.2017-0044
21. Katz, M. L., & Shapiro, C. (1985). Network externalities, competition, and compatibility. American Economic Review, 75(3), 424–440. https://econpapers.repec.org/article/aeaaecrev/v_3a75_3ay_3a1985_3ai_3a3_3ap_3a424-40.htm
22. Mikolov, T., Sutskever, I., Chen, K., Corrado, G. S., & Dean, J. (2013). Distributed representations of words and phrases and their compositionality. In Advances in Neural Information Processing Systems, 26 (pp. 3111–3119). https://proceedings.neurips.cc/paper/2013/hash/9aa42b31882ec039965f3c4923ce901b-Abstract.html
23. Nonaka, I., & Takeuchi, H. (1995). The knowledge-creating company: How Japanese companies create the dynamics of innovation. Oxford University Press. https://academic.oup.com/book/52097
24. Pachidi, S., Berends, H., Faraj, S., & Huysman, M. (2021). Make way for the algorithms: Symbolic actions and change in a regime of knowing. Organization Science, 32(1), 18–41. https://doi.org/10.1287/orsc.2020.1377
25. Parker, G. G., Van Alstyne, M. W., & Choudary, S. P. (2016). Platform revolution: How networked markets are transforming the economy — and how to make them work for you. W. W. Norton & Company. https://wwnorton.co.uk/books/9780393249132-platform-revolution
26. Pasquale, F. (2015). The black box society: The secret algorithms that control money and information. Harvard University Press. https://doi.org/10.4159/harvard.9780674736061
27. Pennington, J., Socher, R., & Manning, C. D. (2014). GloVe: Global vectors for word representation. In Proceedings of EMNLP 2014 (pp. 1532–1543). https://doi.org/10.3115/v1/D14-1162
28. Polanyi, M. (1966). The tacit dimension. Doubleday. https://casbs.stanford.edu/tacit-dimension
29. Shannon, C. E. (1948). A mathematical theory of communication. The Bell System Technical Journal, 27(3), 379–423. https://doi.org/10.1002/j.1538-7305.1948.tb01338.x
30. Shapiro, C., & Varian, H. R. (1999). Information rules: A strategic guide to the network economy. Harvard Business School Press. https://wellcomecollection.org/works/a96xgz6f
31. Srnicek, N. (2017). Platform capitalism. Polity Press. https://www.wiley.com/en-gb/shop/general-philosophy/platform-capitalism-p-9781509504909
32. Stiglitz, J. E. (2000). The contributions of the economics of information to twentieth century economics. The Quarterly Journal of Economics, 115(4), 1441–1478. https://doi.org/10.1162/003355300555015
33. Susskind, R., & Susskind, D. (2015). The future of the professions: How technology will transform the work of human experts. Oxford University Press. https://academic.oup.com/book/40589
34. Varoufakis, Y. (2023). Technofeudalism: What killed capitalism. Bodley Head. https://www.penguin.co.uk/books/451795/technofeudalism-by-varoufakis-yanis/9781529194609
35. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention is all you need. In Advances in Neural Information Processing Systems, 30 (pp. 5998–6008). https://proceedings.neurips.cc/paper_files/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html
36. Zuboff, S. (2019). The age of surveillance capitalism: The fight for a human future at the new frontier of power. PublicAffairs. https://www.hachettebookgroup.com/titles/shoshana-zuboff/the-age-of-surveillance-capitalism/9781610395694/?lens=publicaffairs
