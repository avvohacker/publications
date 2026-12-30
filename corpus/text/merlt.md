## 1. Introduction

Legal reasoning is specialized practical rationality operating through distinctive epistemic structures (Hart, 1961): abstract principles (constitutional values, fundamental rights) providing conceptual scaffolding, and concrete rules (statutory provisions, regulatory requirements) governing particular situations (Dworkin, 1977). Competent legal reasoning requires navigating between these levels through multiple interpretive methodologies. Contemporary LLMs, trained on undifferentiated corpora, can fail to respect this epistemic structure, producing outputs that are linguistically fluent but epistemically unfounded through: (1) epistemic opacity - cannot explain why interpretations are legally valid, (2) structural blindness - miss hierarchical relationships structuring legal knowledge, and (3) methodological monism - collapse different interpretive approaches into single undifferentiated output. If the problem is epistemic, the solution must be architectural: build epistemic structure into system design. MERL-T (Allega & Puzio, 2025b) operationalizes legal epistemology through specialized components that (1) represent legal knowledge structure explicitly (Allega & Puzio, 2025a), (2) reason
according to distinct legal methodologies, and (3) preserve epistemic plurality when disagreement reflects genuine ambiguity (Allega & Puzio, 2025c). This has three architectural consequences: *Explicit Knowledge Representation* (structured knowledge graph (KG) capturing relationships between concepts, norms, principles, precedents), *Methodological Specialization* (distributed across specialized expert modules grounded in distinct legal philosophies), and *Uncertainty Preservation* (preserve disagreement when multiple interpretations are valid). MERL-T implements these through five layers: *Preprocessing* (query understanding + KG enrichment), *Orchestration* (LLM-based routing + retrieval agents), *Reasoning* (four specialized experts + synthesis), *Storage* (multi-database architecture), and *Learning* (community feedback with uncertainty preservation) (Allega & Puzio, 2025c).

## 2. Literature Review on the Five-layer architecture

MERL-T processes Italian legal queries through five interconnected layers:

- A. **Preprocessing Layer:** six-stage adaptive processing: abbreviation expansion, entity extraction, concept mapping, intent classification, complexity estimation, temporal detection. KG Enrichment Engine maps concepts to norms/principles/precedents through graph traversal. (Hamilton et al., 2017)
- B. **Orchestration Layer:** proposed LLM-based Router generates dynamic execution plans selecting retrieval agents (KG Agent, API Agent, VectorDB Agent) and reasoning experts based on query characteristics (Brown et al., 2020; Anthropic, 2024). The experimental router is described in Section 5.
- C. **Reasoning Layer:** four specialized experts (Literal Interpreter, Systemic-Teleological Reasoner, Principles Balancer, Precedent Analyst) perform legal analysis grounded in distinct epistemological frameworks. Synthesizer combines outputs through convergent or divergent synthesis. (Kipf & Welling, 2017)
- D. **Storage Layer:** graph storage for structured relationships, vector storage for semantic search, PostgreSQL for metadata and mappings. The [archived implementation](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/merlt/core/legal_knowledge_graph.py) uses FalkorDB and Qdrant. Data ingestion pipeline processes legislation, jurisprudence, doctrine. (Bordes et al., 2013; Lehmann et al., 2015).
- E. **Learning Layer:** community feedback with dynamic authority weighting enables progressive improvement while maintaining epistemic fidelity (Allega, 2025; Allega & Puzio, 2025c).

## 3. Knowledge graph: encoding legal epistemology

The KG is an epistemic structure making implicit legal relationships explicit and navigable, serving three functions: conceptual scaffolding (representing abstract legal concepts and relationships), provenance grounding (linking concepts to authoritative sources), and temporal navigation (maintaining temporal versions for historical queries).

The KG is a labeled directed graph $G=(V,E,\lambda,\tau)$ where $V$ represents legal entities, $E$ contains directed relationship records with source and target in $V$, $\lambda$ assigns types to vertices and relationships, and $\tau$ assigns temporal validity (intervals or sets of intervals in a time domain). Node types include: *Normative* (it. “Norma”, “Principio”, “Comma/Lettera/Numero”), *Conceptual* (it. “Concetto Giuridico”, “Definizione Legale”), *Jurisprudential* (it. “Sentenza”, “Massima”, “Caso”), and *Doctrinal* (it. “Dottrina”, “Commentario”). Edge types represent: *Structural Relations* (it. “CONTIENE”, “MODIFICA”, “ABROGA”), Semantic Relations (it. “REGOLA”, “DEFINISCE”, “PRESUPPONE”), *Jurisprudential Relations* (it. “APPLICA”, “INTERPRETA”, “SOSTITUISCE”), and *Principled Relations* (it. “CONFLIGGE”, “BILANCIA”, “DERIVA_DA”).

For temporal versioning, each Norma node *n* maintains $\mathrm{Versions}(n) = \{(v_1,[t^s_1,t^e_1]), \dots, (v_k,[t^s_k,t^e_k])\}$ enabling queries at specific times. The KG ensures three epistemic properties: *Explicitness* (implicit relationships become explicit edges), *Navigability* (traverse from concepts to related norms/principles/cases), and *Provenance* (every node/edge includes source metadata). While vector embeddings provide semantic similarity, explicit graph structure distinguishes relationship types, supports complex queries, and makes semantics queryable and explainable. MERL-T uses both: KG for epistemic structure, vectors for flexible retrieval.

## 4. Multi-Expert Reasoning

Legal reasoning is heterogeneous - four methodologies (literal, teleological, principled, precedential) reflect different epistemic commitments: literal treats law as text (semiotic analysis), teleological as purposive system (intentionalist hermeneutics), principled as normative hierarchy (value reasoning), precedential as social practice (analogical reasoning). Attempting all four in a single forward pass may produce epistemically confused outputs. MERL-T implements methodological specialization through four distinct experts:

1. **Literal Interpreter (text-focused perspective):** strict grammatical analysis and ordinary meaning (Kelsen, 1967). Within this expert role, legislative purpose, case law, and constitutional principles are not the primary focus. Activated for clear rules, validity checks. Example: (it.) Art. 1350 c.c. requires written form for the listed transactions, including specified real-estate contracts.
2. **Systemic-teleological Reasoner (legal teleology):** identifies the *ratio legis* and interprets text to achieve purpose while maintaining systemic consistency. Activated for ambiguous text, incomplete norms. Example: (it.) Art. 1350 - why written form? Ensure certainty. The applicable electronic-signature requirements must be assessed under [Art. 21(2-bis) of the Digital Administration Code](https://docs.italia.it/italia/piano-triennale-ict/codice-amministrazione-digitale-docs/it/stabile/_rst/capo_II-sezione_I-articolo_21.html).
3. **Principles Balancer (constitutional principlism):** analyzes principle conflicts through proportionality analysis where applicable (Dworkin, 1977, 1986; Alexy, 2002). Activated for constitutional questions, rights conflicts. Example: defamation balances free expression vs. honor, taking public interest into account.
4. **Precedent Analyst (legal realism):** analyzes how courts actually applied norms in analogous cases (Holmes, 1897). Extracts *ratio decidendi*, tracks temporal evolution, weights by authority. Activated for novel applications, evolving standards. Example: "good faith" in (it.) Art. 1337 c.c. requires consulting relevant decisions (Bench-Capon & Sartor, 2003).

Why four experts? Each embodies a distinct epistemic commitment about legal meaning. Separating experts is intended to support coherence according to epistemic commitments. Each methodology requires specialized context (e.g., constitutional precedents for the Principles Balancer). Separation makes methodology choice visible: which expert(s) consulted, what reasoning each provided, how outputs synthesized.

## 5. LLM-Based orchestration

The Router must decide: which retrieval agents, which experts, what synthesis mode, when to iterate. Traditional MoE systems use learned, input-dependent gating networks (Jacobs et al., 1991; Shazeer et al., 2017). MERL-T proposes LLM-based orchestration: a Router that reasons about execution strategy and produces an *ExecutionPlan* specifying *retrieval_plan*, *reasoning_plan*, *iteration_strategy* with explicit rationale. The [archived experimental implementation](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/merlt/experts/router.py) used rule-based expert selection, with optional hybrid neural routing; the recorded traces do not establish LLM-based planning.

This design aims to offer four advantages: *Interpretability* (explicit rationale for every decision), Adaptability (adapts to novel queries without retraining), *Learning* (improves through feedback on execution plans), and *Compositionality* (decomposes complex queries into sub-plans). The proposed *Iteration Controller* evaluates *ProvisionalAnswer* after each cycle based on confidence, expert consensus, norm ambiguity, and retrieval sufficiency, generating refinement plans when needed until stopping conditions are satisfied.

## 6. Synthesis: preserving epistemic plurality

The Synthesizer integrates expert outputs through two modes: *Convergent Synthesis* (when experts agree on conclusion but reason differently) extracts common conclusion, integrates multiple reasoning lines, preserves methodology attribution, and builds composite provenance. Example: minor's contract - Literal Interpreter cites Art. 2 c.c. (capacity at 18), Systemic-Teleological notes protective purpose. Synthesized answer provides both textual clarity and purposive coherence. *Divergent Synthesis* (when
experts disagree substantively) identifies divergence points, explains sources, presents multiple perspectives with reasoning, and makes methodology visible. Example: journalist publishing private photos - Principles Balancer applies proportionality test (permitted if newsworthy/proportional), Precedent Analyst cites Supreme Court trend (permitted for public figures). Both may favor permission with different justifications - boundary context-dependent requiring case-by-case assessment.

Why preserve disagreement? Legal ambiguity is often a genuine feature of legal materials. Forcing false consensus: (1) misrepresents epistemic state, (2) obscures methodology, (3) reduces practical value. Divergent synthesis respects epistemic plurality - tells the truth about legal complexity.

## 7. Preliminary Empirical Evidence

MERL-T is currently in an early implementation phase. We present preliminary empirical evidence demonstrating proof-of-concept feasibility while acknowledging the significant validation work that remains. Full access to the repository is available via Github.

### 7.1 Knowledge Graph Implementation

The Knowledge Graph component has been implemented and populated with Italian legal sources. The December 2025 EXP-014 record reports 887/887 articles of Book IV of the Italian Civil Code and 595 enrichment contents, with no reported ingestion errors.

**Table 1.** Documented Knowledge Graph Statistics (EXP-014)

| **Metric** | **Value** | **Scope** |
| --- | --- | --- |
| Total Nodes | 27,740 | Documented full ingestion graph |
| Total Relationships | 43,935 | Documented full ingestion graph |
| Civil Code articles ingested | 887/887 | Book IV |
| Relationships per Node | 1.58 | 43,935 / 27,740 |

The relationship-to-node ratio (1.58) describes the documented graph.

**Table 2.** Documented Node Type Distribution (EXP-014)

| **Type** | **Count** | **Percentage** |
| --- | ---: | ---: |
| AttoGiudiziario | 9,917 | 35.75% |
| Dottrina | 2,609 | 9.41% |
| ConcettoGiuridico | 2,571 | 9.27% |
| Comma | 1,798 | 6.48% |
| ModalitaGiuridica | 1,610 | 5.80% |
| Norma | 1,538 | 5.54% |
| Other node types | 7,697 | 27.75% |
| Total | 27,740 | 100% |

Source: [EXP-014 full ingestion record](https://github.com/ALI-Society/IT-ALI-System/tree/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/docs/experiments/EXP-014_full_ingestion).

### 7.2 Retrieval Performance

Semantic search performance was evaluated on a gold standard of 30 queries in EXP-016. Category-level NDCG values exceeded 1, so that metric is not valid as a conventional normalized ranking measure. The median embedding latency was 93 ms.

**Table 3.** Retrieval Benchmark Results (EXP-016)

| **Metric** | **Value** |
| --- | ---: |
| Hit Rate@5 | 96.67% |
| MRR | 0.850 |
| Queries with relevance score 3 in top 5 | 93.33% |
| Median query embedding latency | 92.97 ms |

**Table 4.** Performance by Query Type (EXP-016)

| **Query Type** | **Queries** | **Mean relevance@5 (0–3)** | **Queries with score ≥2 in top 5** |
| --- | ---: | ---: | ---: |
| Legal institution (istituto) | 10 | 1.64 | 100% |
| Concept (concetto) | 10 | 1.02 | 90% |
| Definition (definizione) | 10 | 1.28 | 100% |

Concept queries had lower mean relevance than institution queries in EXP-016. The recorded categories do not establish a general abstraction gradient. The potential difficulty of locating concepts distributed across multiple articles remains a target for future work.

Source: [EXP-016](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/docs/experiments/EXP-016_semantic_benchmark/results.json).

### 7.3 Multi-Expert Pipeline Validation

The four-expert system was tested in nine pipeline runs covering four distinct legal queries with full tracing. Eight runs returned sources; one failed to return sources and another contained a parsing error.

**Table 5.** Expert Latency Breakdown

| **Expert** | **Mean Latency** | **Share of total mean** |
| --- | ---: | ---: |
| Literal Interpreter | 8,682 ms | 15.0% |
| Systemic-Teleological | 11,864 ms | 20.5% |
| Principles Balancer | 10,228 ms | 17.7% |
| Precedent Analyst | 11,133 ms | 19.3% |
| Other pipeline time (residual) | 15,874 ms | 27.5% |
| Total Pipeline | 57,782 ms | 100% |

The Systemic-Teleological expert is the slowest (20.5% of time); verification of consistency with the broader legal system is a possible explanation. The 27.5% residual is total elapsed time less the reported expert times, not separately measured orchestration latency. The total observed range is 47,867–67,001 ms.

**Table 6.** Expert Confidence Scores

| **Expert** | **Mean recorded confidence** | **Observed range** |
| --- | ---: | --- |
| Literal | 0.822 | 0.0–1.0 |
| Systemic | 0.811 | 0.0–1.0 |
| Principles | 0.700 | 0.0–0.9 |
| Precedent | 0.789 | 0.0–0.9 |
| Mean final confidence | 0.788 | 0.0–0.94 |

The Principles Balancer works on abstract concepts (e.g., ‘good faith’) requiring broader interpretation, compared to experts working with more concrete sources. Its mean recorded confidence is 0.700. The seven nonzero recorded scores are all 0.9; the two zero scores include a parsing failure and the failed pipeline run. These model-reported confidence scores do not establish that lower confidence results from greater epistemic uncertainty.

Source: [nine archived pipeline traces](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/empirical-evidence/merl-t/expert-pipeline-trace/pipeline_traces.json).

### 7.4 Source Grounding Analysis

EXP-020 compares the expert system and an LLM baseline on 20 paired queries. The evaluation code treats all listed expert citations as verified and assigns zero hallucination rate to that condition; baseline citations are instead extracted from response text and checked only against the numerical range 1173–2059 (Book IV of the Civil Code). Therefore the recorded grounding and hallucination scores cannot establish a comparative hallucination reduction or factual accuracy. Table 7 reports the descriptive quantities that can be compared from the archived result records, with source entry counts distinguished from unique or independently verified citations.

**Table 7.** Expert System vs. Baseline LLM (EXP-020)

| **Metric** | **Expert System** | **Baseline LLM** | **Delta** |
| --- | ---: | ---: | ---: |
| Recorded source entries per response | 7.95 | 5.85 | +35.9% |
| Average Latency | 14,012 ms | 9,940 ms | +41.0% |

Source: [EXP-020 results](https://github.com/ALI-Society/IT-ALI-System/blob/28a261ac460a4e36a5cad8e995ad62e79a14661a/merlt/docs/experiments/EXP-020_scientific_evaluation/results/experiment_results.json).

### 7.5 Methodological Limitations

1. Sample size: 30 gold standard queries (N=30) and 9 pipeline traces covering 4 distinct query texts. Expansion to N≥100 is planned for Phase 2.
2. Italian Law Only: Current implementation is specific to Italian legal system. Generalization requires architectural adaptation.

**Table 8.** Internal Hypothesis Tally

| **Category** | **Tested** | **Passed** | **Failed** | **Rate** |
| --- | --- | --- | --- | --- |
| Data Ingestion | 10 | 10 | 0 | 100% |
| Knowledge Graph | 4 | 4 | 0 | 100% |
| RAG Retrieval | 15 | 11 | 4 | 73% |
| Expert System | 10 | 4 | 6 | 40% |
| Total | 39 | 29 | 10 | 74% |

The internal hypothesis tally shows 100% success for foundational components (ingestion, KG), while higher-level components (expert reasoning) require iteration. The heterogeneous internal tests do not establish independent production maturity or legal reasoning accuracy.

## 8. Discussion

### 8.1 Architectural necessity

We claim this architecture is necessary for trustworthy legal AI. Legal reasoning requires navigating principles/rules through multiple methodologies (Premise1). This epistemic structure cannot be adequately represented in implicit weights - it must be externalized in explicit components (Premise2). Different methodologies embody mutually exclusive commitments and must be separated for coherence (Premise3). Therefore, trustworthy legal AI must implement explicit knowledge structures (KG), separated interpretive specialists (Experts), and transparent synthesis through orchestrated pipelines. MERL-T's architecture follows necessarily from epistemic requirements of legal reasoning.

### 8.2 Comparative advantages

Compared to monolithic LLMs: explicit KG structure vs. implicit weights, four specialized methodologies vs. undifferentiated reasoning, dynamic planning vs. fixed forward pass, convergent/divergent synthesis vs. single output, provenance tracking vs. opacity, prompt evolution vs. retraining required, high epistemic fidelity vs. collapsed plurality. Compared to standard RAG (Lewis et al., 2020): KG enrichment guides retrieval semantically and structurally vs. pure similarity, orchestrates heterogeneous sources vs. single corpus, provides expert interpretations with provenance vs. document chunks.

### 8.3 Limitations and future work

The four-expert model captures major methodologies but not all approaches (economic analysis, critical legal studies exist). KG requires ongoing curation for new legislation/case law/doctrine (Chalkidis et al., 2020; Ashley, 2017). Multi-expert architecture requires multiple LLM calls increasing latency/cost vs. monolithic models (mitigated through parallel execution, caching, custom models for simpler steps). Current design reflects the Italian legal system - other jurisdictions require adapted architectures. Future work: cross-jurisdictional extension, production optimization, empirical validation with practitioners, integration with additional reasoning paradigms.

### 8.4 Broader implications

For Legal AI Research: architectural choices matter epistemically - system structure determines reasoning capabilities and domain fidelity. For AI Ethics (EU’s High-Level Expert Group on Artificial
Intelligence, 2019): trustworthy AI requires epistemic fidelity where reasoning structure respects domain norms - MERL-T proposes a design for operationalizing such fidelity. For Legal Practice: multi-expert architecture has pedagogical value, making methodologies explicit and comparing outputs to enhance critical thinking about legal reasoning (Allega, 2025; Allega & Puzio, 2025a).

## 9. Conclusion

Trustworthy legal AI requires architectural commitment to epistemic fidelity: system structure must mirror legal reasoning's epistemic structure. Generic LLMs can fail to capture law's dual nature (principles vs. rules) or methodological plurality. MERL-T operationalizes legal epistemology through five layers: KG making implicit relationships explicit, LLM-based Router for dynamic planning, Specialized Experts grounded in distinct philosophies, Synthesis preserving epistemic plurality, and learning enabling evolution through community feedback (Allega & Puzio, 2025c). The design aims at a system that reasons legally - navigating between principles and rules, applying distinct methodologies, preserving uncertainty when appropriate, providing provenance. This is a glass-box design intended to make legal reasoning transparent, auditable, and epistemically grounded. For legal AI, architecture is epistemology. The way we structure the system determines what it can know, how it can reason, and whether outputs are trustworthy. MERL-T demonstrates that architectural choices can operationalize complex domain epistemology, providing a model for trustworthy AI in specialized domains where reasoning structure matters as much as linguistic fluency.

## References

1. Alexy, R. (2002). *A theory of constitutional rights*. Oxford University Press. https://opac.mku.ac.ke/cgi-bin/koha/opac-detail.pl?biblionumber=73374
2. Allega, D. (2025). The Artificial Legal Intelligence Society (ALIS) as an open, multi-sided platform for law-as-computation. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 136–138). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=135
3. Allega, D., & Puzio, G. (2025a). The knowledge commoditization paradox (KCP): Theoretical and practical challenges of AI-driven value extraction in information-intensive organizations. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 66–68). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=66
4. Allega, D., & Puzio, G. (2025b). MERL-T: A multi-expert architecture for trustworthy artificial legal intelligence. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 170–171). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=167
5. Allega, D., & Puzio, G. (2025c). Reinforcement learning from community feedback (RLCF): A novel framework for artificial intelligence in social science domains. In M. Panait, I. G. Rădulescu, B. Tudorică, C. Popescu, & M. C. Voica (Eds.), Book of abstracts: Creativity and Innovation in Digital Economy 2025 (pp. 92–94). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=91
6. Allega, D., Puzio, G., & Rizzo, G. (2026). *MERL-T* (0.1 alpha) [Software]. GitHub. Dedicated repository: https://github.com/ALI-Society/MERL-T. Integrated implementation: https://github.com/ALI-Society/IT-ALI-System/tree/main/merlt. The full empirical traces can be found at https://github.com/ALI-Society/IT-ALI-System/tree/main/empirical-evidence/merlt
7. Allega, D., Puzio, G., & Rizzo, G. (2026). *RLCF* (0.1 alpha) [Software]. GitHub. Dedicated repository: https://github.com/ALI-Society/RLCF. Integrated implementation: https://github.com/ALI-Society/IT-ALI-System/tree/main/merlt/merlt/rlcf. The full empirical traces can be found at https://github.com/ALI-Society/IT-ALI-System/tree/main/empirical-evidence/rlcf
8. Anthropic (2024). *Claude 3 model card* (Technical Report). https://assets.anthropic.com/m/61e7d27f8c8f5919/original/Claude-3-Model-Card.pdf
9. Ashley, K. D. (2017). *Artificial intelligence and legal analytics*. Cambridge University Press. https://www.cambridge.org/core/books/artificial-intelligence-and-legal-analytics/E7D705EEF392501A1DB180645917E7E0
10. Bench-Capon, T., & Sartor, G. (2003). A model of legal reasoning with cases incorporating theories and values. *Artificial Intelligence, 150* (1-2), 97-143. https://www.sciencedirect.com/science/article/pii/S0004370203001085
11. Bordes, A., Usunier, N., Garcia-Duran, A., Weston, J., & Yakhnenko, O. (2013). Translating embeddings for modeling multi-relational data. In *Advances in Neural Information Processing Systems 26* (pp. 2787–2795). https://proceedings.neurips.cc/paper_files/paper/2013/file/1cecc7a77928ca8133fa24680a88d2f9-Paper.pdf
12. Brown, T., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal, P., Neelakantan, A., Shyam, P., Sastry, G., Askell, A., Agarwal, S., Herbert-Voss, A., Krueger, G., Henighan, T., Child, R., Ramesh, A., Ziegler, D. M., Wu, J., Winter, C., … Amodei, D. (2020). Language models are few-shot learners. In *Advances in Neural Information Processing Systems 33* (pp. 1877-1901). https://arxiv.org/abs/2005.14165
13. Chalkidis, I., Fergadiotis, M., Malakasiotis, P., Aletras, N., & Androutsopoulos, I. (2020). LEGAL-BERT: The muppets straight out of law school. In *Findings of the Association for Computational Linguistics: EMNLP 2020* (pp. 2898-2904). https://arxiv.org/abs/2010.02559
14. Dworkin, R. (1977). The model of rules. In *Taking rights seriously* (pp. 14-45). Harvard University Press. https://ndlsearch.ndl.go.jp/books/R100000002-I000006175790
15. Dworkin, R. (1986). *Law's empire*. Harvard University Press. https://elibrary.african-court.org/Record/2261
16. EU’s High-Level Expert Group on Artificial Intelligence. (2019). Ethics guidelines for trustworthy AI. European Commission. https://digital-strategy.ec.europa.eu/en/library/ethics-guidelines-trustworthy-ai
17. Hamilton, W. L., Ying, R., & Leskovec, J. (2017). Inductive representation learning on large graphs. In *Advances in Neural Information Processing Systems 30* (pp. 1024-1034). https://arxiv.org/abs/1706.02216
18. Hart, H. L. A. (1961). *The concept of law*. Oxford University Press. https://catalogue.bnf.fr/ark%3A/12148/cb330386120
19. Holmes, O. W. (1897). The path of the law. *Harvard Law Review, 10* (8), 457-478. https://www.gutenberg.org/files/2373/2373-h/2373-h.htm
20. Jacobs, R. A., Jordan, M. I., Nowlan, S. J., & Hinton, G. E. (1991). Adaptive mixtures of local experts. *Neural Computation, 3* (1), 79-87. https://www.cs.toronto.edu/~fritz/absps/jjnh91.pdf
21. Kelsen, H. (1967). *Pure theory of law* (M. Knight, Trans.). University of California Press. https://www.ucpress.edu/books/pure-theory-of-law/hardcover
22. Kipf, T. N., & Welling, M. (2017). Semi-supervised classification with graph convolutional networks. In *5th International Conference on Learning Representations*. https://arxiv.org/abs/1609.02907
23. Lehmann, J., Isele, R., Jakob, M., Jentzsch, A., Kontokostas, D., Mendes, P. N., Hellmann, S., Morsey, M., van Kleef, P., Auer, S., & Bizer, C. (2015). DBpedia – A large-scale, multilingual knowledge base extracted from Wikipedia. *Semantic Web Journal, 6* (2), 167-195. https://www.semantic-web-journal.net/system/files/swj499.pdf
24. Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. In *Advances in Neural Information Processing Systems 33* (pp. 9459-9474). https://arxiv.org/abs/2005.11401
25. Shazeer, N., Mirhoseini, A., Maziarz, K., Davis, A., Le, Q., Hinton, G., & Dean, J. (2017). Outrageously large neural networks: The sparsely-gated mixture-of-experts layer. In *5th International Conference on Learning Representations*. https://arxiv.org/abs/1701.06538
