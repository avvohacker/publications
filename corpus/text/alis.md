## 1. Introduction

The deployment of artificial intelligence in legal contexts has exposed a fundamental tension. Powerful language models promise to democratize access to legal knowledge, reducing barriers that have historically concentrated expertise within professional guilds (Susskind, 2017; Remus & Levy, 2017). Yet the infrastructure required to deliver these capabilities — computational resources, training data, domain expertise, and regulatory approval — creates new dependencies that may relocate rather than eliminate concentrations of power (Pasquale, 2015).

The current landscape of legal AI is characterized by fragmentation and opacity. Isolated point solutions optimize single tasks without establishing shared, auditable foundations (Surden, 2014). Each vendor constructs proprietary knowledge representations, creating interoperability barriers and vendor lock-in
that limit AI's transformative potential in legal practice (Hildebrandt, 2018). The technical complexity of these systems renders them inaccessible to the legal professionals who must ultimately take responsibility for their outputs, widening the gap between those who build legal AI systems and those who use them (Flood, 2019).

We identify this configuration as the emergence of a techno-legal aristocracy — a power structure formed through the convergence of traditional legal authority and contemporary technical capability. This aristocracy operates through what we term selective permeability: the strategic management of access points that determines who can participate in law-as-computation and under what conditions. Understanding this dynamic requires situating legal AI within broader scholarly conversations about platform economics (Parker et al., 2016; Constantinides et al., 2018) and what Varoufakis (2023) has termed techno-feudalism.

Against this background, we introduce the Artificial Legal Intelligence (ALI) Society (ALIS) as a design framework for community-governed platform infrastructure (Allega, 2025). The ALIS Framework does not claim to resolve the tensions inherent in knowledge commoditization; indeed, as we have argued elsewhere (Allega & Puzio, 2025a), such resolution may be structurally impossible. Rather, it proposes architectural and governance mechanisms designed to make these tensions visible, contestable, and subject to collective deliberation. The framework operationalizes principles derived from our prior work on multi-expert legal reasoning (Allega & Puzio, 2025b) and community-based AI alignment (Allega & Puzio, 2025c), extending them into the domain of platform design.

Our methodology follows design-science research principles (Hevner et al., 2004) combined with platform-ecosystem analysis (Kretschmer et al., 2022). We propose constructing specific artifacts — schemas, protocols, and governance templates — and evaluating them against explicit utility criteria encompassing interoperability, auditability, safety, and maintainability.

## 2. Theoretical Background

### 2.1 The Techno-Legal Aristocracy

The concept of aristocracy invokes hereditary privilege and power concentration through self-reproducing mechanisms. In legal technology, we observe an analogous dynamic: the emergence of a new elite defined not by bloodline but by the capacity to operate simultaneously in legal and technical registers.

The asymmetry is structural. The technical aristocracy — comprising major technology platforms, AI laboratories, and the specialized talent they command — has demonstrated remarkable capacity to absorb other professional aristocracies. Medicine has witnessed technological incursions into diagnostics and drug discovery; finance has been transformed by algorithmic trading and platform-mediated lending (Sundararajan, 2016); academics find knowledge production increasingly dependent on proprietary computational infrastructure.

The legal profession presents a distinctive case. Unlike medicine or finance, law possesses peculiar institutional embeddedness: legal authority is a constitutive feature of the state apparatus itself (Abbott, 1988). This provides the legal profession with institutional and regulatory resources, including licensing and scope-of-practice rules; other regulated professions also possess such resources. Yet legal systems require information infrastructure; legal practice depends on document management, research databases, and increasingly on predictive analytics. The legal aristocracy cannot refuse engagement with the technical aristocracy without sacrificing efficiency gains that competitors will capture.

What emerges is a marriage of convenience conducted in the only language both parties reliably share: money. Commercial transactions mediate the relationship but do not produce mutual understanding. Legal professionals may use AI tools without comprehending their technical foundations; engineers may build legal applications without grasping the epistemic requirements of legal reasoning. The resulting systems may function commercially while failing epistemically.

### 2.2 Platform Dynamics and Techno-Feudalism

The techno-feudalism thesis holds that contemporary digital platforms create new forms of economic extraction paralleling feudal rent-seeking more closely than market competition (Varoufakis, 2023; Durand, 2020). Platform owners extract value through control of essential infrastructure — the digital equivalent of controlling land or trade routes. Zuboff's (2019) analysis of surveillance capitalism emphasizes how platforms extract behavioral data and transform it into prediction products, with concerning implications for legal AI systems trained on attorney work products and client communications.

Platform economics scholarship identifies several power-concentrating mechanisms (Srnicek, 2017; Parker et al., 2016). Network effects create winner-take-all dynamics; data feedback loops reinforce early-mover advantages; switching costs lock users into chosen platforms (Tilson et al., 2013; Eaton et al., 2015). Legal AI platforms exhibit all these dynamics while adding domain-specific complications: legal knowledge varies by jurisdiction, practice area, and interpretive tradition, creating opportunities for specialization strategies while professional and regulatory constraints reinforce the techno-legal aristocracy configuration.

### 2.3 The Knowledge Commoditization Paradox

Underlying the techno-legal aristocracy is the knowledge commoditization paradox (Allega & Puzio, 2025a): the simultaneous necessity and impossibility of reducing complex organizational knowledge to tradable computational representations. Hart (1961) distinguishes primary and secondary rules; Dworkin (1977), in his critique of legal positivism, distinguishes legal rules and principles. The distinction between concrete rules and interpretive principles informs our account of legal reasoning. Competent legal reasoning requires navigating between these levels through multiple methodologies embodying distinct epistemological commitments (Allega & Puzio, 2025b). Generic large language models, trained on undifferentiated corpora, collapse this epistemic structure into statistical patterns producing linguistically fluent but legally unfounded outputs.

The process of semantic vectorization introduces what we term semantic entropy: progressive degradation of contextual information through successive abstraction layers. Arrow's (1962) foundational analysis identified the information paradox — buyers cannot assess value without consuming information — while digital reproduction exhibits near-zero marginal costs. Yet creating high-quality legal knowledge representations requires substantial domain expertise, computational resources, and iterative refinement. Organizations face a dilemma: oversimplified representations failing to capture domain complexity, or elaborate encoding schemes reintroducing the transaction costs digitalization was meant to eliminate.

### 2.4 Legal Epistemology and Computational Representation

Legal reasoning possesses characteristics complicating computational representation beyond general knowledge management challenges. Dworkin (1986) argued that law operates as an interpretive enterprise where legal propositions derive truth conditions from constructive interpretation of legal practice as a whole. Alexy's (2002) theory formalizes this process, identifying rational discourse rules distinguishing valid from invalid legal arguments. A legal AI generating conclusions without exposing supporting reasoning violates basic legal epistemology requirements, regardless of correctness. Moreover, legal systems exhibit what Luhmann (1993) characterized as operational closure combined with cognitive openness. Law determines validity through internal operations while remaining cognitively open to other social systems. Legal AI systems cannot simply import external accuracy or efficiency standards; they must operate according to criteria law itself recognizes as legitimate. Recent developments demonstrate that AI systems can achieve remarkable performance on legal examinations (Katz et al., 2024), yet such metrics capture only a fraction of what constitutes competent legal reasoning.

## 3. The ALI Society Framework

### 3.1 Design Philosophy: Integration, Not Translation

The ALI Society represents a design framework for community-governed platform infrastructure addressing the challenges identified above. The framework emerges from a specific diagnosis: the techno-legal aristocracy operates through the absence of a shared language adequate to law-as-computation demands.

One response would be translation: training specialists to render legal concepts in technical terms and vice versa. But translation preserves language separateness; the translator remains external to both domains. The ALI Society proposes instead integration: developing a new language — conceptual, computational, and institutional — incorporating elements of both legal and technical reasoning while reducible to neither. This integrative aspiration draws on insights from network-based social production (Benkler, 2006; Castells, 2015) and emerging practices in online dispute resolution (Katsh & Rabinovich-Einy, 2017).

### 3.2 The Four-Layer Architecture

The following diagram represents the four-layer architecture of the ALI Society framework, illustrating the flow of information and the distribution of openness and control mechanisms across each layer.

Note that, in the graphic rendering, the order of the layers sees the last layer (the Application Layer) at the top and the first layer (the Commons Layer) at the bottom, in coherence with the technical stacks.

<div class="figure-box">
<div class="ali-stack">
<div class="ali-layer application">
<div class="ali-layer-name">Application Layer</div>
<div class="ali-layer-items">Third-Party Applications · Custom Workflows · Professional Services</div>
<div class="ali-layer-row">
<div class="ali-layer-control"><strong>CONTROL:</strong> Proprietary enhancements, curated datasets, professional warranties</div>
<div class="ali-layer-open"><strong>OPENNESS:</strong> Permissive building on shared infrastructure, interoperability standards</div>
</div>
</div>
<div class="ali-arrow">▲ ▼</div>
<div class="ali-layer governance">
<div class="ali-layer-name">Governance Layer</div>
<div class="ali-layer-items">Transparency Charter · Safety Review Board · RLCF Mechanisms · Contributor Agreements</div>
<div class="ali-layer-row">
<div class="ali-layer-control"><strong>CONTROL:</strong> Participation criteria, expertise filtering, safety review authority</div>
<div class="ali-layer-open"><strong>OPENNESS:</strong> Visible processes, public deliberation records, auditable decisions</div>
</div>
</div>
<div class="ali-arrow">▲ ▼</div>
<div class="ali-layer service">
<div class="ali-layer-name">Service Layer</div>
<div class="ali-layer-items">Retrieval APIs · Verification Services · Reasoning Engine · Risk Assessment · Safety Gates</div>
<div class="ali-layer-row">
<div class="ali-layer-control"><strong>CONTROL:</strong> Authentication required, abuse monitoring, rate limiting, policy routing</div>
<div class="ali-layer-open"><strong>OPENNESS:</strong> Public API documentation, explainable outputs, provenance tracking</div>
</div>
</div>
<div class="ali-arrow">▲ ▼</div>
<div class="ali-layer commons">
<div class="ali-layer-name">Commons Layer</div>
<div class="ali-layer-items">Legal Knowledge Graph · Open Ontologies · Citation Graphs · Argument Tree Schemas</div>
<div class="ali-layer-row">
<div class="ali-layer-control"><strong>CONTROL:</strong> Curation standards, validation requirements, change review processes</div>
<div class="ali-layer-open"><strong>OPENNESS:</strong> CC-licensed schemas, full version histories, unrestricted inspection and use</div>
</div>
</div>
</div>
<div class="figure-caption">Figure 1. The ALI Stack Architecture showing the four-layer structure with bidirectional information flows (▲▼). Each layer displays its primary components and the distribution of control mechanisms versus openness mechanisms. The Commons Layer (bottom) provides maximally open foundational infrastructure, while upper layers implement progressively selective permeability to balance accessibility with integrity.</div>
</div>

**The Commons Layer** provides foundational infrastructure: open ontologies mapping legal concepts across jurisdictions; citation graphs tracing authority connections; and argument-tree schemas representing legal reasoning structure in machine-processable form. These assets are designed as non-rival public goods.

The Legal Knowledge Graph (LKG) represents the most substantial component. Building on our prior work (Allega & Puzio, 2025b), the LKG is designed as a labeled directed graph $G=(V,E,\lambda,\tau)$ where $V$ represents legal entities, $E$ represents typed directed relationships, $\lambda$ assigns types, and $\tau$ assigns temporal validity. Node types include normative entities, conceptual entities, jurisprudential entities, and doctrinal entities. Temporal versioning enables queries at specific points, supporting both synchronic and diachronic analysis.

Argument Trees capture legal reasoning's fundamentally argumentative structure — claims, warrants, evidence, and counter-arguments as first-class computational objects — enabling automated reasoning support, transparency, and learning.

**The Service Layer** delivers computational capabilities through standardized APIs: retrieval (semantic search with citation-based ranking), verification (checking claims against authoritative sources), reasoning (inference with provenance tracking), and risk assessment. Following our analysis of epistemic requirements (Allega & Puzio, 2025b), outputs must expose supporting reasoning, not merely provide answers. Safety Gates implement data minimization, redaction, and policy-based routing. **The Governance Layer** addresses legitimacy: by what authority are platform decisions made? A Transparency Charter establishes information disclosure principles. Contributor Agreements specify terms for Commons Layer contributions. Safety Review processes evaluate new services against risk criteria.

Importantly, the Governance Layer incorporates mechanisms from our RLCF work (Allega & Puzio, 2025c): dynamic authority scoring weighting contributions by demonstrated competence, uncertainty-preserving aggregation maintaining legitimate disagreement, and Devil's Advocate mechanisms challenging emerging orthodoxies.
**The Application Layer** enables differentiated private offerings built on shared foundations (Allega, 2025). Third-party developers add proprietary value through specialized expertise, curated datasets, custom workflows, or professional warranties. This separation serves both economic purposes (sustainable business models) and epistemic purposes (distinguishing verified foundations from interpretive applications).

## 4. Governance Mechanisms

### 4.1 Selective Permeability as Design Principle

Platform governance faces fundamental tension: excessive openness enables exploitation; excessive control replicates aristocratic concentrations. The ALIS framework reverses the use of selective permeability, transforming it from a closure mechanism to a governance tool.

| **Layer** | **Openness Mechanisms** | **Control Mechanisms** | **Design Rationale** |
| --- | --- | --- | --- |
| **Commons** | Open ontologies under<br>CC licenses; public<br>citation graphs; full<br>version histories;<br>unrestricted inspection,<br>use, and criticism of all<br>schemas and argument<br>structures | Curation standards<br>enforced by community<br>review; validation<br>requirements for<br>contributions; formal<br>change review processes<br>before integration | Maximize positive<br>externalities from shared<br>knowledge infrastructure<br>while maintaining<br>quality through peer<br>validation; foundational<br>assets as non-rival public<br>goods |
| **Service** | Publicly documented<br>APIs; explainable<br>outputs with full<br>provenance tracking;<br>standardized interfaces<br>enabling interoperability | Authentication required<br>for access; abuse<br>monitoring and rate<br>limiting; Safety Gates<br>implementing data<br>minimization, PII<br>redaction, policy-based<br>routing | Enable broad access to<br>computational<br>capabilities while<br>preventing misuse;<br>ensure accountability<br>through explainability;<br>protect sensitive data<br>through technical<br>safeguards |
| **Governance** | Visible governance<br>processes; public<br>deliberation records;<br>auditable decision trails;<br>published Transparency<br>Charter and Contributor<br>Agreements | Participation criteria<br>filtering for expertise<br>and good faith; Safety<br>Review Board authority<br>to block deployments;<br>dynamic authority<br>scoring (RLCF)<br>weighting contributions | Balance transparency<br>with deliberative<br>integrity; resist capture<br>by dominant interests;<br>ensure governance<br>evolves through<br>community learning<br>while maintaining<br>legitimacy |
| **Application** | Permissive building on<br>shared infrastructure;<br>standardized<br>interoperability<br>requirements; freedom<br>to innovate within safety<br>constraints | Proprietary<br>enhancements remain<br>private; curated datasets<br>under commercial terms;<br>professional warranties<br>and liability structures | Enable commercial<br>sustainability and<br>innovation incentives;<br>maintain clear distinction<br>between verified<br>commons and<br>proprietary<br>interpretations; support<br>diverse business models |

**Table 1.** Distribution of openness and control mechanisms across the four layers of the ALIS Framework. The design reflects the principle of selective permeability: maximal openness at the foundational Commons Layer progressively gives way to controlled access at higher layers, balancing the epistemic benefits of transparency with the practical requirements of sustainability, safety, and commercial viability.

With this understanding (and use) of selective permeability, the Commons Layer is maximally open. The Service Layer is selectively permeable: APIs publicly documented but access authenticated. The Governance Layer balances transparency with deliberative integrity. The Application Layer is basically permissive, subject to interoperability and safety requirements.

### 4.2 Authority and Expertise Recognition

Traditional professional guilds establish authority through credentialing systems providing prima facie competence indicators (Noordegraaf, 2015). Platform governance must address expertise recognition without relying solely on such credentials, which may exclude relevant knowledge holders.

The ALIS Framework proposes dynamic authority scoring (Allega & Puzio, 2025c). Authority scores combine baseline credentials with track record metrics and recent performance indicators. Critically, authority is domain-specific. The formula $A(t) = \alpha \cdot B + \beta \cdot T(t-1) + \gamma \cdot P(t)$ weights these components. If all scores and weights lie in [0,1] and α + β + γ = 1, the composite also lies in [0,1]. The choice of weights can emphasize demonstrated competence over formal credentials; it requires calibration. This creates pathways for expertise recognition not dependent on existing power structures.

### 4.3 Preserving Epistemic Plurality

Legal domains frequently exhibit legitimate disagreement reflecting different but defensible views about legal authority's nature and sources. The ALIS Framework proposes uncertainty-preserving aggregation mechanisms intended to maintain plurality. When expert contributors disagree beyond threshold levels (measured by normalized Shannon entropy), the system preserves structured disagreement representations. Users receive not the answer but a map of competing answers, supporting arguments, and relative standing.

The Devil's Advocate system is intended to expose dominant views to systematic challenge, drawing on Alexy's (2002) discourse-theoretic requirements: all claims must be challengeable, and determining which argument prevails requires seriously entertaining alternatives.

### 4.4 Transparency and Auditability

Current legal AI system opacity fundamentally conflicts with legal accountability requirements. The ALIS Framework proposes audit mechanisms to make outputs traceable to informational sources and reasoning steps. Audit logs would support reproducibility and external review. The design target is end-to-end transparency: given any query, the system produces not merely an answer but a linked evidence bundle and traversable argument tree enabling human verification. For legal applications, where accountability ultimately rests with human professionals, such transparency is essential.

## 5. Discussion

### 5.1 Implications for Legal Practice and Education

The ALIS Framework would alter relationships between legal professionals and computational tools. Current AI systems position lawyers as consumers of externally developed capabilities. The ALIS Framework proposes that legal professionals become contributors to shared infrastructure whose development they can influence and whose operations they can inspect and contest (cf. Hänninen et al., 2018, on an internal retail platform).

This repositioning has educational implications. If law-as-computation becomes recognized practice, legal education must prepare students for critical engagement. The framework's transparency features — particularly Argument Tree representations — provide pedagogical resources: students can examine computational legal reasoning representations, identify limitations, and develop skills for working with AI systems as collaborators rather than oracles.

Access-to-justice implications are significant. Legal services remain expensive and unevenly distributed. The open Commons Layer could support low-cost legal information services, extending basic legal awareness to underserved populations while navigating unauthorized practice concerns.

### 5.2 Implications for AI Governance

The ALIS Framework contributes to AI governance conversations by illustrating how domain-specific requirements can be built into technical architecture. Much AI governance discussion focuses on general-purpose systems and horizontal regulations; the ALIS Framework illustrates vertical governance — mechanisms tailored to particular domain epistemologies and institutional contexts. The framework is designed with the EU Artificial Intelligence Act (Regulation (EU) 2024/1689) in view. High-risk classification depends on intended use under Article 6 and Annex III, including point 8(a) for specified judicial and comparable alternative dispute resolution uses; design features alone do not establish regulatory compliance. By separating commons from applications, implementing dynamic rather than hereditary authority, and preserving rather than collapsing plurality, the framework attempts to capture platform organization efficiency benefits while avoiding concentration pathologies.

### 5.3 Limitations and Future Research

This paper presents a design framework, not an implemented system. Future research should include sandboxed trials, user studies examining practitioner interactions, and longitudinal governance mechanism assessments. Several design questions remain open: authority scoring parameters require empirical calibration; uncertainty thresholds must balance informativeness against confusion; Safety Review Board criteria need detailed specification.

Jurisdictional scope presents both challenge and opportunity. Implementation will necessarily begin within specific jurisdictions — the Italian legal system provides our initial reference point. Cross-jurisdictional extension represents a substantial future research agenda.

Economic sustainability remains uncertain. The framework assumes Commons Layer funding through non-commercial sources while Application Layer revenues sustain private development. Alternative models — cooperative ownership, data trusts, hybrid licensing — deserve exploration.

## 6. Conclusion

This paper has examined the emergence of a techno-legal aristocracy at the intersection of legal authority and technical capability and proposed the ALI Society framework as a design response. The analysis identified how platform dynamics in legal AI simultaneously promise democratization and enable new concentrations; characterized this configuration through selective permeability and the knowledge commoditization paradox; and developed an architectural framework intended to navigate resulting tensions.

The ALIS Framework's four-layer architecture — Commons, Service, Governance, and Application layers — operationalizes a particular vision: publicly funded and openly accessible at foundational levels, commercially vibrant at application levels, with governance mechanisms maintaining accountability while enabling evolution. Whether this vision is achievable depends on factors beyond architectural design — political will, institutional capacity, market dynamics, and community choices. Trustworthy AI in legal domains requires not merely applying technical capabilities to legal problems nor regulating technical systems through legal mechanisms but developing integrated forms of reasoning and practice honoring commitments from both domains. The ALI Society framework is an attempt to specify what such integration might look like architecturally and institutionally. It offers not a solution but a proposal — a structured starting point for community deliberation determining how law and computation will shape each other in coming years.

Our contribution lies in demonstrating that identified tensions — between openness and control, expertise and accessibility, efficiency and integrity — are navigable through deliberate design, even if not definitively resolvable. The techno-legal aristocracy is not inevitable; it is a particular configuration emerging from particular choices. Different choices, embodied in different architectures, governance mechanisms, and institutional arrangements, can yield different configurations.

## References

1. Abbott, A. (1988). The system of professions: An essay on the division of expert labor. University of Chicago Press. https://doi.org/10.7208/chicago/9780226189666.001.0001
2. Alexy, R. (2002). A theory of constitutional rights. Oxford University Press. https://opac.mku.ac.ke/cgi-bin/koha/opac-detail.pl?biblionumber=73374
3. Allega, D. (2025). The artificial legal intelligence society (ALIS) as an open, multi-sided platform for law-as-computation. In M. Panait, I. Rădulescu, B. Tudorică, C. Popescu, & M. Cătălin Voica (Eds.), Creativity and Innovation in Digital Economy: Book of Abstracts (pp. 136–138). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=135
4. Allega, D., & Puzio, G. (2025a). The knowledge commoditization paradox (KCP): Theoretical and practical challenges of AI-driven value extraction in information-intensive organizations. In M. Panait, I. Rădulescu, B. Tudorică, C. Popescu, & M. Cătălin Voica (Eds.), Creativity and Innovation in Digital Economy: Book of Abstracts (pp. 66–68). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=66
5. Allega, D., & Puzio, G. (2025b). MERL-T: A multi-expert architecture for trustworthy artificial legal intelligence. In M. Panait, I. Rădulescu, B. Tudorică, C. Popescu, & M. Cătălin Voica (Eds.), Creativity and Innovation in Digital Economy: Book of Abstracts (pp. 170–171). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=167
6. Allega, D., & Puzio, G. (2025c). Reinforcement learning from community feedback (RLCF): A novel framework for artificial intelligence in social science domains. In M. Panait, I. Rădulescu, B. Tudorică, C. Popescu, & M. Cătălin Voica (Eds.), Creativity and Innovation in Digital Economy: Book of Abstracts (pp. 92–94). Petroleum-Gas University of Ploiești Publishing House. ISSN: 2971-9798 https://cide25.upg-elearning.ro/wp-content/uploads/2025/11/Abstracts-Book_CIDE2025v4.pdf#page=91
7. Allega, D., Puzio, G., & Rizzo, G. (2026). *MERL-T* (0.1 alpha) [Software]. GitHub. Dedicated repository: https://github.com/ALI-Society/MERL-T. Integrated implementation: https://github.com/ALI-Society/IT-ALI-System/tree/main/merlt. The full empirical traces can be found at https://github.com/ALI-Society/IT-ALI-System/tree/main/empirical-evidence/merlt
8. Allega, D., Puzio, G., & Rizzo, G. (2026). *RLCF* (0.1 alpha) [Software]. GitHub. Dedicated repository: https://github.com/ALI-Society/RLCF. Integrated implementation: https://github.com/ALI-Society/IT-ALI-System/tree/main/merlt/merlt/rlcf. The full empirical traces can be found at https://github.com/ALI-Society/IT-ALI-System/tree/main/empirical-evidence/rlcf
9. Arrow, K. J. (1962). Economic welfare and the allocation of resources for invention. In The rate and direction of inventive activity: Economic and social factors (pp. 609–626). Princeton University Press. https://doi.org/10.1515/9781400879762-024
10. Benkler, Y. (2006). The wealth of networks: How social production transforms markets and freedom. Yale University Press. https://www.jstor.org/stable/j.ctt1njknw
11. Castells, M. (2015). Networks of outrage and hope: Social movements in the Internet age (2nd ed.). Polity Press. https://www.wiley.com/en-gb/shop/general-introductory-political-science/networks-of-outrage-and-hope-social-movements-in-the-internet-age-2nd-edition-p-9780745695792
12. Constantinides, P., Henfridsson, O., & Parker, G. G. (2018). Platforms and infrastructures in the digital age. Information Systems Research, 29(2), 381–400. https://doi.org/10.1287/isre.2018.0794
13. Durand, C. (2020). Techno-féodalisme: Critique de l'économie numérique. Zones. https://www.editions-zones.fr/livres/technofeodalisme/
14. Dworkin, R. (1977). The model of rules. In *Taking rights seriously* (pp. 14-45). Harvard University Press. https://ndlsearch.ndl.go.jp/books/R100000002-I000006175790
15. Dworkin, R. (1986). Law's empire. Harvard University Press. https://elibrary.african-court.org/Record/2261
16. Eaton, B., Elaluf-Calderwood, S., Sørensen, C., & Yoo, Y. (2015). Distributed tuning of boundary resources: The case of Apple's iOS service system. MIS Quarterly, 39(1), 217–243. https://doi.org/10.25300/MISQ/2015/39.1.10
17. European Parliament and Council of the European Union. (2024). Regulation (EU) 2024/1689 (Artificial Intelligence Act). Official Journal of the European Union, L, 2024/1689. https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng
18. Flood, J. A. (2019). Legal professionals of the future: Their ethos, role and skills. In M. DeStefano & G. Dobrauz-Saldapenna (Eds.), New suits: Appetite for disruption in the legal world. Stämpfli Verlag. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3315855
19. Hänninen, M., Rusanen, O., & Paavola, L. (2018). Creating the foundation for a functioning internal platform. In A. Smedlund, A. Lindblom, & L. Mitronen (Eds.), Collaborative value co-creation in the platform economy (pp. 147–165). Springer. https://doi.org/10.1007/978-981-10-8956-5_8
20. Hart, H. L. A. (1961). The concept of law. Oxford University Press. https://catalogue.bnf.fr/ark%3A/12148/cb330386120
21. Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. MIS Quarterly, 28(1), 75–105. https://doi.org/10.2307/25148625
22. Hildebrandt, M. (2018). Law as computation in the era of artificial legal intelligence: Speaking law to the power of statistics. University of Toronto Law Journal, 68(S1), 12–35. https://doi.org/10.3138/utlj.2017-0044
23. Katsh, E., & Rabinovich-Einy, O. (2017). Digital justice: Technology and the Internet of disputes. Oxford University Press. https://doi.org/10.1093/acprof:oso/9780190464585.001.0001
24. Katz, D. M., Bommarito, M. J., Gao, S., & Arredondo, P. (2024). GPT-4 passes the bar exam. Philosophical Transactions of the Royal Society A, 382(2270), 20230254. https://doi.org/10.1098/rsta.2023.0254
25. Kretschmer, T., Leiponen, A., Schilling, M. A., & Vasudeva, G. (2022). Platform ecosystems as meta-organizations: Implications for platform strategies. Strategic Management Journal, 43(3), 405–424. https://doi.org/10.1002/smj.3250
26. Luhmann, N. (1993). Das Recht der Gesellschaft. Suhrkamp. https://katalog.bibliothek.kit.edu/bib/96224
27. Noordegraaf, M. (2015). Hybrid professionalism and beyond: (New) forms of public professionalism in changing organizational and societal contexts. Journal of Professions and Organization, 2(2), 187–206. https://doi.org/10.1093/jpo/jov002
28. Parker, G. G., Van Alstyne, M. W., & Choudary, S. P. (2016). Platform revolution: How networked markets are transforming the economy — and how to make them work for you. W. W. Norton & Company. https://wwnorton.co.uk/books/9780393249132-platform-revolution
29. Pasquale, F. (2015). The black box society: The secret algorithms that control money and information. Harvard University Press. https://doi.org/10.4159/harvard.9780674736061
30. Remus, D., & Levy, F. (2017). Can robots be lawyers? Computers, lawyers, and the practice of law. Georgetown Journal of Legal Ethics, 30(3), 501–558. https://papers.ssrn.com/sol3/Papers.cfm?abstract_id=2701092
31. Srnicek, N. (2017). Platform capitalism. Polity Press. https://www.wiley.com/en-gb/shop/general-philosophy/platform-capitalism-p-9781509504909
32. Sundararajan, A. (2016). The sharing economy: The end of employment and the rise of crowd-based capitalism. MIT Press. https://www.jstor.org/stable/j.ctt1c2cqh3
33. Surden, H. (2014). Machine learning and law. Washington Law Review, 89(1), 87–115. https://digitalcommons.law.uw.edu/wlr/vol89/iss1/5
34. Susskind, R. (2017). Tomorrow's lawyers: An introduction to your future (2nd ed.). Oxford University Press. https://ci.nii.ac.jp/ncid/BB24916958
35. Tilson, D., Sørensen, C., & Lyytinen, K. (2013). Platform complexity: Lessons from the music industry. Proceedings of the 46th Hawaii International Conference on System Sciences (HICSS), 4625–4634. IEEE. https://doi.org/10.1109/HICSS.2013.449
36. Varoufakis, Y. (2023). Technofeudalism: What killed capitalism. Bodley Head. https://www.penguin.co.uk/books/451795/technofeudalism-by-varoufakis-yanis/9781529194609
37. Zuboff, S. (2019). The age of surveillance capitalism: The fight for a human future at the new frontier of power. PublicAffairs. https://www.hachettebookgroup.com/titles/shoshana-zuboff/the-age-of-surveillance-capitalism/9781610395694/?lens=publicaffairs
