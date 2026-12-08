# Literature Review - verified comparison (Phase-I, provisional)

**Status:** working draft compiled on 7 Dec 2026. Every paper below was checked against at least one page
that was actually opened (publisher page, proceedings page, DOI landing page, arXiv page or the paper's own PDF).
Fields that could not be confirmed are marked **UNVERIFIED**. Do not fill them in from memory; check the DOI
landing page before citing.

**Rules we follow**
* Preprints (arXiv-only) are labelled as preprints. They are **not** peer-reviewed publications.
* A summary marked UNVERIFIED means the abstract was not read. Nothing about that paper's method may be claimed
  until a team member reads the full text.
* IEEE Xplore was **not** searched directly (access limits), so IEEE papers are under-represented. Searching IEEE
  Xplore, ACM DL and ScienceDirect through the college library is an open task (see `research_gap.md`).

## 1. Comparison table

| # | Paper (short) | Year | Venue (type) | DOI | Graph? | Federated? | Fraud/AML? | Data | Relevance to RakshaPay |
|---|---|---|---|---|---|---|---|---|---|
| D | Lopez-Rojas et al., PaySim | 2016 | EMSS 2016 (conf.) | none found | - | - | yes | PaySim | Our dataset |
| 1 | Weber et al., Elliptic GCN AML | 2019 | KDD'19 workshop / arXiv | 10.48550/arXiv.1908.02591 | yes | no | AML | Elliptic | RF beat GCN - baseline caution |
| 2 | Liu et al., PC-GNN | 2021 | WWW'21, ACM (conf.) | 10.1145/3442381.3449989 | yes | no | yes | review + financial | Imbalance-aware GNN |
| 3 | Dou et al., CARE-GNN | 2020 | CIKM'20, ACM (conf.) | 10.1145/3340531.3411903 | yes | no | yes | Yelp, Amazon | Fraud-specific GNN baseline |
| 4 | Altman et al., AMLworld | 2023 | NeurIPS D&B (conf.) | 10.52202/075280-1300 | yes | no | AML | AMLworld | Second-dataset candidate |
| 5 | Cheng et al., GNN fraud review | 2025 | Frontiers of Computer Science, Springer/HEP (journal) | 10.1007/s11704-024-40474-y | yes | no | yes | survey | Background survey |
| 6 | Yang et al., FFD | 2019 | BigData 2019, Springer LNCS 11514 (conf.) | 10.1007/978-3-030-23551-2_2 | no | yes | card | European card | Early FL-for-fraud |
| 7 | Zheng et al., Fed. meta-learning | 2020 | IJCAI-20 (conf.) | 10.24963/ijcai.2020/642 | no | yes | card | card | FL fraud at top venue |
| 8 | Abadi et al., Starlit | 2024 | arXiv **preprint** | none found | no | yes (vertical) | yes | PETs challenge data | Cross-institution threat model |
| 9 | Zhang et al., FedSage+ | 2021 | NeurIPS 2021 (conf.) | none found | yes | yes | no | citation graphs | Subgraph FL = our setting |
| 10 | He et al., FedGraphNN | 2021 | arXiv **preprint** | none found | yes | yes | no | 36 datasets | FL-vs-central gap benchmark |
| 11 | Xie et al., GCFL | 2021 | NeurIPS 2021 (conf.) | none found | yes | yes | no | graph classification | Non-IID graph FL |
| 12 | Chen et al., VFGNN | 2022 | IJCAI-22 (conf.) | 10.24963/ijcai.2022/272 | yes | yes (vertical) | no | node classification | Vertical contrast |
| 13 | Suzumura et al. | 2019 | arXiv **preprint** | none found | yes | yes | financial crime | UK FCA TechSprint | Earliest FGL-for-financial-crime |
| 14 | Tang & Liang | 2024 | Expert Systems with Applications, Elsevier (journal) | 10.1016/j.eswa.2024.124979 | yes | yes | card | **UNVERIFIED** | **Closest peer-reviewed; read first** |
| 15 | Xia & Saha, FinGraphFL | 2025 | Mathematics, MDPI (journal) | 10.3390/math13091396 | yes (GAT) | yes (+DP) | card | HaoDai 2018, EU card 2023 | Close work |
| 16 | Bashir et al. | 2026 | Data Mining and Knowledge Discovery, Springer (journal) | 10.1007/s10618-026-01192-0 | yes | yes | AML | **UNVERIFIED** | Close, recent; read first |
| 17 | Pan et al., 2SFGL | 2023 | arXiv **preprint** | none found | yes | yes (FedAvg) | review fraud | Amazon, Yelp | Method very close (FedAvg+GraphSAGE) |
| 18 | Commey et al., FedGraph-VASP | 2026 | arXiv **preprint** | none found | yes | yes | AML (crypto) | Elliptic, Ethereum | Cross-institution edges |
| 19 | Losavio et al. | 2026 | arXiv **preprint** | none found | yes | yes | AML | AMLworld, up to 32 silos | Very close to "simulated banks" |
| 20 | Tian et al., CSGM | 2025 | WWW'25, ACM (conf.) | 10.1145/3696410.3714576 | yes | **no** (sketches) | AML | - | Non-FL alternative |
| 21 | Zhu et al., Deep Leakage from Gradients | 2019 | NeurIPS 2019 (conf.) | none found | - | yes | - | - | Updates can leak data |
| 22 | Melis et al., feature leakage | 2019 | IEEE S&P 2019 (conf.) | 10.1109/SP.2019.00029 | - | yes | - | - | Malicious participant |
| 23 | Nasr et al., white-box MIA | 2019 | IEEE S&P 2019 (conf.) | 10.1109/SP.2019.00065 | - | yes | - | - | Membership inference |
| 24 | Bonawitz et al., secure aggregation | 2017 | ACM CCS'17 (conf.) | 10.1145/3133956.3133982 | - | yes | - | - | Mitigation (future work) |
| 25 | McMahan et al., FedAvg | 2017 | AISTATS 2017, PMLR 54 (conf.) | none (PMLR) | - | yes | - | - | Our aggregation algorithm |
| 26 | Li et al., FedProx | 2020 | MLSys 2020 (conf.) | none found | - | yes | - | - | Non-IID baseline (future) |
| 27 | Zhao et al., non-IID FL | 2018 | arXiv **preprint** | 10.48550/arXiv.1806.00582 | - | yes | - | - | Label skew hurts FedAvg |
| 28 | Hsu et al., Dirichlet partition | 2019 | arXiv **preprint** | none found | - | yes | - | - | Our non-IID partition method |
| 29 | Kairouz et al., FL open problems | 2021 | Foundations and Trends in ML (journal) | 10.1561/2200000083 | - | yes | - | - | Background; cross-silo FL |

## 2. What the table tells us (provisional)

1. **FL + GNN for fraud/AML already exists** (rows 13-19). RakshaPay must not call the combination novel.
2. The **closest peer-reviewed works** are Tang & Liang 2024 (ESWA) and Bashir et al. 2026 (DMKD). Their abstracts
   were **not** read during this review. This is the most important open reading task.
3. Strong recent preprints (Losavio et al. 2026, FedGraph-VASP 2026) study multi-silo federated GNNs and the
   problem of edges between institutions. Cross-bank edge loss is therefore **not** a new problem either.
4. Weber et al. 2019 found that a Random Forest beat a GCN on Elliptic. That is why RakshaPay keeps strong
   non-graph baselines and reports an edge-only control model next to its GNN.
5. Privacy papers (rows 21-24) show that sharing model updates can leak information. This is the basis for our
   statement that the prototype gives no formal privacy guarantee.

## 3. Detailed verified entries

The entries below give full author lists, venues, URLs, open-access copies, summaries and how each was verified.

## 0. Dataset paper

### 0.1 PaySim
- **Title:** PaySim: A financial mobile money simulator for fraud detection (the proceedings index prints it as "Paysim: a financial mobile money simulator for fraud detection")
- **Authors:** Edgar Alonso Lopez-Rojas, Ahmad Elmir, Stefan Axelsson (initials E. A. Lopez-Rojas, A. Elmir, S. Axelsson as printed; the full first names Ahmad and Stefan are UNVERIFIED)
- **Year:** 2016
- **Venue:** Proceedings of the 28th European Modeling and Simulation Symposium (EMSS 2016), part of the 13th International Multidisciplinary Modeling & Simulation Multiconference (I3M 2016), Larnaca, Cyprus, 26–28 Sept 2016. Eds. A. G. Bruzzone, F. Longo, E. Jimenez, L. S. Louca, L. Zhang. ISBN 978-1-5108-3077-6 (Curran print edition).
- **Pages:** 249–255
- **Type:** Conference
- **DOI:** **none found.** The official EMSS proceedings page lists no DOI.
- **Official URL:** https://msc-les.org/proceedings/emss/emss2016/emss2016_249.html
- **Open access:** same page (msc-les.org hosts the proceedings)
- **Summary:** Describes PaySim, a simulator that generates synthetic mobile-money transactions with injected fraud for testing fraud detection. (The details of how it was calibrated, reportedly on real mobile-money logs from an African country, were not read on a fetched page and are UNVERIFIED. Check the PDF.)
- **Relevance:** This is RakshaPay's dataset. Cite it whenever PaySim is used. Partitioning PaySim into "simulated banks" is the project's own design and should be described as that.
- **Verified via:** msc-les.org proceedings page (title, authors, pages 249–255, date 2016-09-25, no DOI). The Curran table of contents (https://www.proceedings.com/content/032/032102webtoc.pdf) gives the proceedings name, location, editors and ISBN, and lists the paper on p. 249.

---

## 1. GNNs for financial fraud detection

### 1.1 Elliptic / GCN for Bitcoin AML
- **Title:** Anti-Money Laundering in Bitcoin: Experimenting with Graph Convolutional Networks for Financial Forensics
- **Authors:** Mark Weber, Giacomo Domeniconi, Jie Chen, Daniel Karl I. Weidele, Claudio Bellei, Tom Robinson, Charles E. Leiserson
- **Year:** 2019
- **Venue:** arXiv comment: "Tutorial in the Anomaly Detection in Finance [workshop], SIGKDD Conference on Knowledge Discovery and Data Mining" (KDD 2019 workshop)
- **Type:** Workshop paper / arXiv. We found no archival proceedings version, so cite it as the arXiv preprint and add a note about the KDD'19 workshop.
- **DOI:** 10.48550/arXiv.1908.02591 (arXiv-issued DOI only)
- **URL / OA:** https://arxiv.org/abs/1908.02591
- **Summary:** Releases the Elliptic dataset (a labelled graph of 200K+ Bitcoin transactions) and benchmarks logistic regression, random forest and GCNs for detecting illicit transactions. Random forest performs best, and the authors suggest combining tree-based and graph methods.
- **Relevance:** A standard reference for GNN-based AML. Its finding that tree models beat GCN is a useful baseline caution for RakshaPay.
- **Verified via:** arXiv abstract page.

### 1.2 PC-GNN
- **Title:** Pick and Choose: A GNN-based Imbalanced Learning Approach for Fraud Detection
- **Authors:** Yang Liu, Xiang Ao, Zidi Qin, Jianfeng Chi, Jinghua Feng, Hao Yang, Qing He
- **Year:** 2021
- **Venue:** Proceedings of the Web Conference 2021 (WWW '21), 19–23 April 2021, virtual event (Ljubljana, Slovenia), ACM
- **Type:** Conference
- **DOI:** 10.1145/3442381.3449989
- **Official URL:** https://doi.org/10.1145/3442381.3449989
- **OA:** https://ponderly.github.io/pub/PCGNN_WWW2021.pdf (author copy)
- **Pages:** UNVERIFIED
- **Summary:** Proposes PC-GNN, which handles class imbalance in graph fraud detection with a label-balanced node sampler and a learnable neighbour "pick and choose" step. Evaluated on two opinion-fraud datasets and two financial-fraud datasets.
- **Relevance:** Fraud labels in PaySim are highly imbalanced (roughly 0.1% fraud). PC-GNN is a key reference for imbalance-aware GNNs.
- **Verified via:** author-hosted PDF, which prints the ACM reference format and DOI.

### 1.3 CARE-GNN
- **Title:** Enhancing Graph Neural Network-based Fraud Detectors against Camouflaged Fraudsters
- **Authors:** Yingtong Dou, Zhiwei Liu, Li Sun, Yutong Deng, Hao Peng, Philip S. Yu
- **Year:** 2020
- **Venue:** Proceedings of the 29th ACM International Conference on Information & Knowledge Management (CIKM '20), 19–23 Oct 2020, virtual event, Ireland
- **Type:** Conference
- **DOI:** 10.1145/3340531.3411903
- **Official URL:** https://doi.org/10.1145/3340531.3411903
- **OA:** https://arxiv.org/abs/2008.08692
- **Pages:** UNVERIFIED
- **Summary:** Proposes CARE-GNN, which counters feature and relation camouflage by fraudsters. It uses label-aware similarity, top-p neighbour selection tuned with reinforcement learning, and relation-aware aggregation. Evaluated on Yelp and Amazon review-fraud graphs.
- **Relevance:** A canonical fraud-specific GNN baseline. Its camouflage argument also applies to transaction fraud.
- **Verified via:** arXiv abstract page (shows the CIKM'20 comment and the DOI).

### 1.4 IBM AML synthetic data (AMLworld)
- **Title:** Realistic Synthetic Financial Transactions for Anti-Money Laundering Models
- **Authors:** Erik Altman, Jovan Blanuša, Luc von Niederhäusern, Béni Egressy, Andreea Anghel, Kubilay Atasu
- **Year:** 2023
- **Venue:** Advances in Neural Information Processing Systems 36 (NeurIPS 2023), Datasets and Benchmarks Track
- **Pages:** 29851–29874
- **Type:** Conference (D&B track, peer-reviewed)
- **DOI:** 10.52202/075280-1300 (as shown on the NeurIPS proceedings page)
- **Official URL:** https://proceedings.neurips.cc/paper_files/paper/2023/hash/5f38404edff6f3f642d6fa5892479c42-Abstract.html
- **OA:** https://arxiv.org/abs/2306.16424
- **Summary:** Presents an agent-based generator of synthetic financial transactions calibrated to real data, and releases AML datasets (AMLworld) with complete laundering labels. Argues that synthetic data is better for benchmarking because real-world labels are incomplete.
- **Relevance:** The strongest modern justification for using simulated data (as with PaySim), and a candidate second dataset for RakshaPay.
- **Verified via:** NeurIPS proceedings abstract page.

### 1.5 Survey
- **Title:** Graph neural networks for financial fraud detection: a review
- **Authors:** Dawei Cheng, Yao Zou, Sheng Xiang, Changjun Jiang
- **Year:** 2025 (online 2024-12-12)
- **Venue:** Frontiers of Computer Science, vol. 19, no. 9, article 199609 (Higher Education Press / Springer)
- **Type:** Journal (review)
- **DOI:** 10.1007/s11704-024-40474-y
- **Official URL:** https://journal.hep.com.cn/fcs/EN/10.1007/s11704-024-40474-y
- **OA:** https://arxiv.org/abs/2411.05815
- **Summary:** Organises more than 100 studies on GNNs for financial fraud detection into a single framework. Discusses deployment and design choices, and open challenges in scalability, adaptability and interpretability.
- **Relevance:** A citable recent survey for the background chapter.
- **Verified via:** journal.hep.com.cn article page.

---

## 2. Federated learning for fraud detection (non-graph)

### 2.1 FFD
- **Title:** FFD: A Federated Learning Based Method for Credit Card Fraud Detection
- **Authors:** Wensi Yang, Yuhang Zhang, Kejiang Ye, Li Li, Cheng-Zhong Xu (printed as W. Yang, Y. Zhang, K. Ye, L. Li, C.-Z. Xu; the full first names are UNVERIFIED)
- **Year:** 2019
- **Venue:** Big Data – BigData 2019 (8th International Congress, held as part of the Services Conference Federation, SCF 2019), eds. K. Chen, S. Seshadri, L.-J. Zhang. Lecture Notes in Computer Science, vol. 11514, Springer
- **Pages:** UNVERIFIED
- **Type:** Conference (LNCS)
- **DOI:** 10.1007/978-3-030-23551-2_2
- **Official URL:** https://doi.org/10.1007/978-3-030-23551-2_2
- **OA:** https://www.fst.um.edu.mo/personal/wp-content/uploads/2022/07/FederatedLearningBasedMeth.pdf (author institution copy; not opened)
- **Summary:** Banks jointly train a credit-card fraud model with federated learning, using SMOTE to handle imbalance. Reports about 95.5% AUC on the European cardholder dataset, roughly 10% above the non-federated baseline.
- **Relevance:** The earliest widely cited FL-for-fraud paper. Non-graph, so it is a direct contrast to RakshaPay.
- **Verified via:** Springer chapter page (rd.springer.com).

### 2.2 Federated meta-learning for card fraud
- **Title:** Federated Meta-Learning for Fraudulent Credit Card Detection
- **Authors:** Wenbo Zheng, Lan Yan, Chao Gou, Fei-Yue Wang
- **Year:** 2020
- **Venue:** Proceedings of the Twenty-Ninth International Joint Conference on Artificial Intelligence (IJCAI-20), Special Track on AI in FinTech
- **Pages:** 4654–4660
- **Type:** Conference
- **DOI:** 10.24963/ijcai.2020/642
- **Official / OA URL:** https://www.ijcai.org/proceedings/2020/642
- **Summary:** Banks collaboratively train a fraud classifier by aggregating local updates. Adds triplet-style metric learning and a meta-learning classifier that compares each sample against K negatives.
- **Relevance:** Shows FL for fraud at a top AI venue. Non-graph.
- **Verified via:** IJCAI proceedings page.

### 2.3 Starlit (preprint)
- **Title:** Starlit: Privacy-Preserving Federated Learning to Enhance Financial Fraud Detection
- **Authors:** Aydin Abadi, Bradley Doyle, Francesco Gini, Kieron Guinamard, Sasi Kumar Murakonda, Jack Liddell, Paul Mellor, Steven J. Murdoch, Mohammad Naseri, Hector Page, George Theodorakopoulos, Suzanne Weller
- **Year:** 2024 (arXiv v2, 22 Jan 2024)
- **Venue:** **Preprint-only as far as verified.** Peer-reviewed venue UNVERIFIED.
- **DOI:** none found (beyond the arXiv identifier 2401.10765)
- **URL:** https://arxiv.org/abs/2401.10765
- **Summary:** A vertical-style FL pipeline (SecureBoost, private set intersection, local DP) that combines a payment network's transactions with partner-bank account flags. The paper says it won a joint first prize in the UK–US PETs Prize Challenge. It is not graph-based.
- **Relevance:** A realistic cross-institution fraud FL design with a payment-network-plus-banks threat model. A useful contrast to horizontal FedAvg across banks.
- **Verified via:** arXiv PDF.

---

## 3. Federated graph learning (general)

### 3.1 FedSage / FedSage+
- **Title:** Subgraph Federated Learning with Missing Neighbor Generation
- **Authors:** Ke Zhang, Carl Yang, Xiaoxiao Li, Lichao Sun, Siu Ming Yiu
- **Year:** 2021
- **Venue:** Advances in Neural Information Processing Systems 34 (NeurIPS 2021), pp. 6671–6682
- **Type:** Conference
- **DOI:** none found (NeurIPS 2021 proceedings pages carry no DOI)
- **Official URL:** https://papers.neurips.cc/paper/2021/hash/34adeb8e3242824038aa65460a47c29e-Abstract.html
- **OA:** https://arxiv.org/abs/2106.13430
- **Summary:** FedSage trains GraphSAGE with FedAvg over clients that each hold a subgraph. FedSage+ adds a generator for neighbours that are missing because cross-client edges are cut.
- **Relevance:** **Directly matches RakshaPay's setting.** Splitting PaySim by bank produces local subgraphs and loses inter-bank edges, which is the subgraph-FL problem. FedSage+ is the natural baseline.
- **Verified via:** NeurIPS proceedings page.

### 3.2 FedGraphNN (preprint)
- **Title:** FedGraphNN: A Federated Learning System and Benchmark for Graph Neural Networks
- **Authors:** Chaoyang He, Keshav Balasubramanian, Emir Ceyani, et al. (14 authors, including Carl Yang, Philip S. Yu, Salman Avestimehr)
- **Year:** 2021 (arXiv v1 14 Apr 2021; v2 8 Sep 2021)
- **Venue:** **Preprint-only as verified.** A search result points to an ICLR 2021 virtual page (iclr.cc/virtual/2021/4186), which suggests an ICLR 2021 workshop, but we did not confirm this, so treat it as UNVERIFIED.
- **DOI:** none found
- **URL:** https://arxiv.org/abs/2104.07145
- **Summary:** An open benchmark and system (36 datasets, 7 domains) for federated GNNs. Finds that federated GNNs usually underperform centralised ones on non-IID splits.
- **Relevance:** A benchmark and framework reference. Its centralised-versus-federated gap is exactly what RakshaPay should measure.
- **Verified via:** arXiv abstract page.

### 3.3 GCFL
- **Title:** Federated Graph Classification over Non-IID Graphs
- **Authors:** Han Xie, Jing Ma, Li Xiong, Carl Yang
- **Year:** 2021
- **Venue:** NeurIPS 2021 (Advances in Neural Information Processing Systems 34); pages UNVERIFIED
- **Type:** Conference
- **DOI:** none found
- **Official URL:** https://neurips.cc/virtual/2021/poster/27233
- **OA:** https://arxiv.org/abs/2106.13423
- **Summary:** Shows that graphs held by different clients are non-IID in structure and features. Proposes GCFL, which clusters clients by GNN gradients, and GCFL+, which uses dynamic time warping on gradient sequences.
- **Relevance:** Non-IID-ness specific to graph FL. Relevant if the simulated banks have heterogeneous customer and fraud profiles.
- **Verified via:** NeurIPS virtual poster page.

### 3.4 VFGNN (vertical)
- **Title:** Vertically Federated Graph Neural Network for Privacy-Preserving Node Classification
- **Authors:** Chaochao Chen, Jun Zhou, Longfei Zheng, Huiwen Wu, Lingjuan Lyu, Jia Wu, Bingzhe Wu, Ziqi Liu, Li Wang, Xiaolin Zheng
- **Year:** 2022
- **Venue:** Proceedings of the Thirty-First International Joint Conference on Artificial Intelligence (IJCAI-22), Main Track, pp. 1959–1965
- **Type:** Conference
- **DOI:** 10.24963/ijcai.2022/272
- **Official URL:** https://ijcai.org/proceedings/2022/272
- **OA:** https://arxiv.org/abs/2005.11903
- **Summary:** A federated GNN for node classification when node features, edges and labels are split vertically across data holders. Private computation stays local, the rest goes to a semi-honest server, and DP limits leakage.
- **Relevance:** Represents the vertical-FL alternative (for example, a bank and a payment processor holding different views of the same accounts). RakshaPay is horizontal, so cite it as contrast.
- **Verified via:** IJCAI proceedings page.

---

## 4. Federated graph learning for fraud / AML (closest work)

### 4.1 Suzumura et al. (preprint)
- **Title:** Towards Federated Graph Learning for Collaborative Financial Crimes Detection
- **Authors:** Toyotaro Suzumura, Yi Zhou, Nathalie Baracaldo, Guangnan Ye, Keith Houck, Ryo Kawahara, Ali Anwar, Lucia Larise Stavarache, Yuji Watanabe, Pablo Loyola, Daniel Klyashtorny, Heiko Ludwig, Kumar Bhaskaran (arXiv page spells the third author "Natahalie"; probably a typo)
- **Year:** 2019 (arXiv, 19 Sep 2019)
- **Venue:** **Preprint-only as verified.** No journal-ref on arXiv.
- **DOI:** none found
- **URL:** https://arxiv.org/abs/1909.12946
- **Summary:** An IBM proposal for a federated graph learning platform that lets financial institutions collaborate on money-laundering detection under privacy and regulatory constraints. Reports that the federated model beats local models by 20% on the UK FCA TechSprint dataset.
- **Relevance:** The earliest FGL-for-financial-crime paper we found. The closest early prior work.
- **Verified via:** arXiv abstract page.

### 4.2 Tang & Liang (Elsevier ESWA)
- **Title:** Credit card fraud detection based on federated graph learning
- **Authors:** Yuncan Tang, Yongquan Liang
- **Year:** 2024
- **Venue:** Expert Systems with Applications (Elsevier), article 124979; volume UNVERIFIED
- **Type:** Journal
- **DOI:** 10.1016/j.eswa.2024.124979
- **Official URL:** https://www.sciencedirect.com/science/article/abs/pii/S0957417424018463 (the page did not load for us)
- **OA:** none found
- **Summary:** **UNVERIFIED.** We could not retrieve the abstract. The title indicates federated graph learning for credit-card fraud. Its method, FL setting (horizontal or vertical) and datasets need checking.
- **Relevance:** Probably the closest peer-reviewed match (FGL + fraud, Elsevier journal). **Read it before claiming novelty.**
- **Verified via:** bibliographic metadata only (title, authors, year, article number, DOI) from the OUCI index (https://ouci.dntb.gov.ua/works/4KVDgD37), with the DOI cross-checked against the ACM DL and ScienceDirect URLs returned by search.

### 4.3 FinGraphFL (MDPI)
- **Title:** FinGraphFL: Financial Graph-Based Federated Learning for Enhanced Credit Card Fraud Detection
- **Authors:** Zhenyu Xia, Suvash C. Saha
- **Year:** 2025
- **Venue:** Mathematics (MDPI), vol. 13, no. 9, article 1396
- **Type:** Journal (MDPI, open access; note that MDPI venues are viewed less favourably by some reviewers)
- **DOI:** 10.3390/math13091396
- **Official / OA URL:** https://www.mdpi.com/2227-7390/13/9/1396
- **Summary:** Federated learning with Graph Attention Networks over transaction relationships, plus differential privacy, across financial institutions. Reports 0.978 and 0.984 accuracy on the 2018 HaoDai Cup (China) dataset and a 2023 European cardholder dataset.
- **Relevance:** Close work (FL + GNN + DP for card fraud). It uses neither PaySim nor a subgraph-FL formulation, as far as the abstract shows.
- **Verified via:** MDPI article page.

### 4.4 Bashir, Verma & Mohan (Springer DMKD)
- **Title:** Hybrid federated continual graph contrastive learning for evolving money laundering threats
- **Authors:** Zarka Bashir, Mridula Verma, C. Krishna Mohan
- **Year:** 2026 (online 25 Feb 2026)
- **Venue:** Data Mining and Knowledge Discovery (Springer), vol. 40, no. 2, article 19
- **Type:** Journal
- **DOI:** 10.1007/s10618-026-01192-0
- **Official URL:** https://link.springer.com/article/10.1007/s10618-026-01192-0 (the page did not load for us)
- **Summary:** **Abstract UNVERIFIED** (only Crossref metadata was retrieved). A related NeurIPS 2026 WiML poster by Bashir & Mohan ("FC2L", https://neurips.cc/virtual/2026/163758) describes a federated continual graph contrastive framework for cross-bank AML on the AMLSim and IBM-AML benchmarks. The journal paper is probably related but we have not confirmed that.
- **Relevance:** A very recent close work (federated + graph + AML) in a strong Springer journal.
- **Verified via:** Crossref works record (api.crossref.org/works/10.1007/S10618-026-01192-0, fetched via WebFetch).

### 4.5 2SFGL (preprint)
- **Title:** 2SFGL: A Simple And Robust Protocol For Graph-Based Fraud Detection
- **Authors:** Zhirui Pan, Guangzhong Wang, Zhaoning Li, Lifeng Chen, Yang Bian, Zhongyuan Lai
- **Year:** 2023 (arXiv, 12 Oct 2023)
- **Venue:** **Preprint-only as verified**
- **DOI:** none found
- **URL:** https://arxiv.org/abs/2310.08335
- **Summary:** Stage 1 virtually fuses multiparty graphs using private set intersection and DP edge values. Stage 2 trains GCN or GraphSAGE with FedAvg. Evaluated on the Amazon and Yelp fraud graphs.
- **Relevance:** FedAvg + GCN/GraphSAGE for fraud, which is methodologically very close to RakshaPay, but evaluated on review fraud, not financial transactions.
- **Verified via:** arXiv PDF.

### 4.6 FedGraph-VASP (preprint)
- **Title:** FedGraph-VASP: Privacy-Preserving Federated Graph Learning with Post-Quantum Security for Cross-Institutional Anti-Money Laundering
- **Authors:** Daniel Commey, Matilda Nkoom, Yousef Alsenani, Sena G. Hounsinou, Garth V. Crosby
- **Year:** 2026 (arXiv, 25 Jan 2026)
- **Venue:** **Preprint-only as verified**
- **DOI:** none found
- **URL:** https://arxiv.org/abs/2601.17935
- **Summary:** Crypto exchanges (VASPs) share only compressed GNN embeddings of boundary accounts, with post-quantum encryption. Compared against FedSage+ on Elliptic (better) and an Ethereum fraud dataset (worse), and includes an embedding-inversion privacy audit.
- **Relevance:** Close work that uses FedSage+ as a baseline and handles cross-institution edges explicitly.
- **Verified via:** arXiv abstract page.

### 4.7 Losavio et al. (preprint)
- **Title:** Pricing Cross-Bank Context in Federated Anti-Money Laundering
- **Authors:** Lidia Losavio, Dario Fenoglio, Martin Gjoreski, Marc Langheinrich
- **Year:** 2026 (arXiv, 27 Oct 2026)
- **Venue:** **Preprint-only as verified**
- **DOI:** none found
- **URL:** https://arxiv.org/abs/2610.35996
- **Summary:** Studies how much cross-bank context (transaction counts, counterparty GNN states) improves federated GNN AML detection, and how privacy noise erodes that value. Uses AMLworld HI-Small, six GNN backbones and up to 32 silos.
- **Relevance:** Very close to RakshaPay's "simulated banks" setup (multi-silo GNN AML on synthetic data). Check it carefully.
- **Verified via:** arXiv abstract page.

### 4.8 Related, not FL: Tian et al. (WWW 2025)
- **Title:** Towards Collaborative Anti-Money Laundering Among Financial Institutions
- **Authors:** Zhihua Tian, Yuan Ding, Xiang Yu, Enchao Gong, Jian Liu, Kui Ren
- **Year:** 2025
- **Venue:** Proceedings of the ACM Web Conference 2025 (WWW '25), Sydney, 28 Apr – 2 May 2025
- **Type:** Conference
- **DOI:** 10.1145/3696410.3714576
- **OA:** https://arxiv.org/abs/2502.19952
- **Summary:** CSGM: two institutions detect cross-institution scatter-gather laundering patterns over their transaction graphs, exchanging only MinHash/LSH and Bloom-filter sketches. It is privacy-preserving graph mining, **not federated learning**.
- **Relevance:** An alternative non-learning approach to the same cross-bank-edge problem.
- **Verified via:** arXiv PDF (prints the ACM reference and DOI).

---

## 5. Privacy risks in FL

### 5.1 Deep Leakage from Gradients
- **Authors:** Ligeng Zhu, Zhijian Liu, Song Han
- **Year:** 2019
- **Venue:** Advances in Neural Information Processing Systems 32 (NeurIPS 2019); pages UNVERIFIED
- **Type:** Conference
- **DOI:** none found
- **URLs:** https://neurips.cc/virtual/2019/poster/14387 ; PDF https://papers.nips.cc/paper_files/paper/2019/file/60a6c4002cc7b29142def8871531281a-Paper.pdf ; OA https://arxiv.org/abs/1906.08935
- **Summary:** Shows that training inputs and labels can be reconstructed from shared gradients by optimising dummy data to match them.
- **Relevance:** Motivates why sending raw gradients or updates from banks is not automatically private.
- **Verified via:** NeurIPS virtual poster page.

### 5.2 Feature leakage
- **Title:** Exploiting Unintended Feature Leakage in Collaborative Learning
- **Authors:** Luca Melis, Congzheng Song, Emiliano De Cristofaro, Vitaly Shmatikov
- **Year:** 2019
- **Venue:** 2019 IEEE Symposium on Security and Privacy (SP), pp. 691–706
- **Type:** Conference
- **DOI:** 10.1109/SP.2019.00029
- **OA:** https://arxiv.org/abs/1805.04049
- **Summary:** An adversarial participant can infer membership and properties of other participants' data from model updates in collaborative and federated learning.
- **Relevance:** A threat model for a malicious bank in the federation.
- **Verified via:** library catalogue record of the IEEE entry (bib-bvb.de, gives the DOI and pages), NSF PAR page (pages), and the arXiv PDF (S&P 2019 note).

### 5.3 White-box membership inference
- **Title:** Comprehensive Privacy Analysis of Deep Learning: Passive and Active White-box Inference Attacks against Centralized and Federated Learning
- **Authors:** Milad Nasr, Reza Shokri, Amir Houmansadr
- **Year:** 2019
- **Venue:** 2019 IEEE Symposium on Security and Privacy (SP); pages UNVERIFIED
- **Type:** Conference
- **DOI:** 10.1109/SP.2019.00065
- **OA:** https://arxiv.org/abs/1812.00910 ; author copy https://www.comp.nus.edu.sg/~reza/files/Shokri-SP2019.pdf
- **Summary:** Gradient-based white-box membership inference attacks. Shows that both passive and active participants and the server in FL can infer training-set membership.
- **Relevance:** Server-side and participant-side membership risk for bank customers' transactions.
- **Verified via:** arXiv abstract page (DOI) and the author PDF (title and authors). The venue is consistent with the DOI prefix and the IEEE S&P 2019 slide link found in search.

### 5.4 Secure aggregation
- **Title:** Practical Secure Aggregation for Privacy-Preserving Machine Learning
- **Authors:** Keith Bonawitz, Vladimir Ivanov, Ben Kreuter, Antonio Marcedone, H. Brendan McMahan, Sarvar Patel, Daniel Ramage, Aaron Segal, Karn Seth
- **Year:** 2017
- **Venue:** Proceedings of the 2017 ACM SIGSAC Conference on Computer and Communications Security (CCS '17), Dallas, TX, pp. 1175–1191
- **Type:** Conference
- **DOI:** 10.1145/3133956.3133982
- **OA:** https://acmccs.github.io/papers/p1175-bonawitzA.pdf
- **Summary:** A dropout-robust protocol that lets the server learn only the sum of client updates. Proven secure against honest-but-curious and active adversaries.
- **Relevance:** A standard mitigation that RakshaPay can cite (or implement through Flower) against server-side inspection of updates.
- **Verified via:** the CCS-hosted PDF (ACM block with DOI).

---

## 6. FedAvg and non-IID FL

### 6.1 FedAvg
- **Title:** Communication-Efficient Learning of Deep Networks from Decentralized Data
- **Authors:** H. Brendan McMahan, Eider Moore, Daniel Ramage, Seth Hampson, Blaise Agüera y Arcas
- **Year:** 2017
- **Venue:** Proceedings of the 20th International Conference on Artificial Intelligence and Statistics (AISTATS 2017), PMLR vol. 54, pp. 1273–1282
- **Type:** Conference
- **DOI:** none (PMLR does not issue DOIs)
- **Official URL:** https://proceedings.mlr.press/v54/mcmahan17a.html
- **OA:** https://arxiv.org/abs/1602.05629
- **Summary:** Introduces federated learning and the FederatedAveraging algorithm.
- **Relevance:** The aggregation algorithm RakshaPay uses.
- **Verified via:** PMLR page.

### 6.2 FedProx
- **Title:** Federated Optimization in Heterogeneous Networks
- **Authors:** Tian Li, Anit Kumar Sahu, Manzil Zaheer, Maziar Sanjabi, Ameet Talwalkar, Virginia Smith
- **Year:** 2020
- **Venue:** Proceedings of Machine Learning and Systems 2 (MLSys 2020), Austin, TX, pp. 429–450 (the proceedings volume number "2" is UNVERIFIED; the metadata gave no volume)
- **Type:** Conference
- **DOI:** none found
- **URL:** https://proceedings.mlsys.org/paper_files/paper/2020/file/1f5fe83998a09396ebe6477d9475ba0c-Metadata.json ; OA https://arxiv.org/abs/1812.06127
- **Summary:** Adds a proximal term to local objectives so FL stays stable under statistical and system heterogeneity, with convergence guarantees.
- **Relevance:** The obvious baseline to compare against FedAvg under non-IID bank partitions.
- **Verified via:** MLSys proceedings metadata file.

### 6.3 Non-IID weight divergence (preprint)
- **Title:** Federated Learning with Non-IID Data
- **Authors:** Yue Zhao, Meng Li, Liangzhen Lai, Naveen Suda, Damon Civin, Vikas Chandra
- **Year:** 2018
- **Venue:** **arXiv preprint only** (no journal-ref)
- **DOI:** 10.48550/arXiv.1806.00582
- **URL:** https://arxiv.org/abs/1806.00582
- **Summary:** FedAvg accuracy drops sharply (up to about 55%) with skewed label distributions. The paper explains this with weight divergence (EMD) and proposes sharing a small global dataset.
- **Relevance:** Explains why fraud-rate skew across simulated banks will hurt FedAvg.
- **Verified via:** arXiv abstract page.

### 6.4 Dirichlet partitioning (preprint)
- **Title:** Measuring the Effects of Non-Identical Data Distribution for Federated Visual Classification
- **Authors:** Tzu-Ming Harry Hsu, Hang Qi, Matthew Brown
- **Year:** 2019
- **Venue:** **arXiv preprint only** (first page marked "Preprint. Under review."; no later venue verified)
- **DOI:** none found
- **URL:** https://arxiv.org/abs/1909.06335
- **Summary:** Samples client class distributions from q ~ Dir(αp), where α controls heterogeneity. Shows FedAvg degrading as α shrinks and server momentum helping.
- **Relevance:** The standard citation for Dirichlet(α) non-IID partitioning of PaySim across banks.
- **Verified via:** arXiv abstract page and PDF (Dirichlet sentence confirmed).

### 6.5 FL survey
- **Title:** Advances and Open Problems in Federated Learning
- **Authors:** Peter Kairouz, H. Brendan McMahan, Brendan Avent, et al. (59 authors)
- **Year:** 2021
- **Venue:** Foundations and Trends in Machine Learning, vol. 14, no. 1–2, pp. 1–210 (now publishers)
- **Type:** Journal (monograph)
- **DOI:** 10.1561/2200000083
- **Official URL:** https://nowpublishers.com/article/Details/MAL-083
- **OA:** https://arxiv.org/abs/1912.04977
- **Summary:** A comprehensive survey of FL: cross-device versus cross-silo, non-IID data, privacy, robustness and fairness.
- **Relevance:** The background reference. RakshaPay is a cross-silo setting in its terms.
- **Verified via:** now publishers article page.

---
