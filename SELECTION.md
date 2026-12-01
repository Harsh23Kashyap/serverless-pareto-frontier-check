# Paper selection: Boris Grot

Speed rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. The contact thread is with Shyam Jesalpura about serverless query cost and latency modeling, so papers from that line were considered first. No pre-screen file exists at tracker/eligibility/boris-grot-edinburgh.json (checked 2026-12-01).

Gate: CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment under 30 minutes on CPU, scale where the effect still shows, no wall-clock timing claim.

## Candidate 1: Odyssey
- Title: Odyssey: An End-to-End System for Pareto-Optimal Serverless Query Processing.
- Venue and year: arXiv 2510.24307v2, October 2025 (cs.DB, cs.DC). No peer-reviewed venue stated in the source.
- Authors: Shengda Zhu and Shyam Jesalpura (equal contribution), Amir Shaikhha, Antonio Barbalace, Boris Grot. All five list The University of Edinburgh in the LaTeX source. Boris Grot is last author.
- Open access: https://arxiv.org/abs/2510.24307v2 (PDF and LaTeX source bundle).
- Code: none released. Introduction: "we plan to open source Odyssey upon publication." github.com/ease-lab/odyssey returns 404; the ease-lab organization repository list has no Odyssey repository (checked 2026-12-01). Code license: not applicable.
- Data: TPC-H, generated locally (for example DuckDB's tpch extension, pip install duckdb, MIT license). Only stage cardinalities are needed for the planner experiment.
- Gate:
  - authorship: pass.
  - access: pass, arXiv.
  - artifact: fail as released code. A separately implemented local model is possible, because the paper gives Algorithm 1 (stage space generation), Algorithm 2 (Incremental Pareto Boundary Search), heuristics H1 to H5, and the appendix time and money equations with several constants (40 ms provider invocation, 10 ms per worker above 1000, 300 MB/s for the first 150 MB then 70 MB/s, throttling a = 0.65, b = 0.66 above 5500 requests per second, 1770 MB per core).
  - data: pass.
  - compute fit: pass for the planner result (Section 7.4.1, Figure 9a), pure Python over a cost model, no cloud. The Lambda execution results (Figures 6 to 8, 10, 11, 12) need AWS and are out of scope.
  - scale: the effect (exhaustive space grows with stage count, incremental frontier stays near 1,000 configurations) shows at 1 to 7 stages, where exhaustive search is still enumerable on a laptop.
- Substance scores: scientific value 22/30, centrality 23/25, headroom 15/20, scale invariance 12/15, application and fit 10/10. Total 82/100.

## Candidate 2: Spandana
- Title: Spandana: Reconciling Strict SLOs with Low Cost under Fine-Grained Load Fluctuations.
- Venue and year: ACM SoCC 2026 per the repository README; arXiv 2606.30533v2.
- Authors: Dilina Dehigama, Shyam Jesalpura, Zeyu Xu, Marton Nemeth, Shengda Zhu, Marios Kogias, Boris Grot (arXiv metadata). Affiliations not checked in this stage.
- Code: https://github.com/ease-lab/Spandana, Go 1.24.1. LICENSE, LICENSE.md, LICENSE.txt and COPYING all return 404 on the main branch, so no license: private use only.
- Data: traces/README.md says the trace archive "will be available separately soon"; not public on 2026-12-01.
- Gate: artifact fail (Go, Kubernetes cluster, k6, Docker image build, AWS serverless backends), data fail (traces unreleased), license fail. Not scored.

## Chosen paper
Chosen: Odyssey (Candidate 1). It is the only candidate whose primary planner result can run on a CPU laptop, it is the paper closest to the existing Shyam thread, and Candidate 2 fails on data and license.

Caveat the orchestrator must see: Odyssey fails the strict "pip or npm code" clause because no code is released. The reproduction target is the planner result only, Section 7.4.1 and Figure 9a, rebuilt as a separately implemented local validation in Python from Algorithms 1 and 2 and the appendix cost model. The claim to test is a count of configurations kept versus enumerated and an exact frontier match against exhaustive search; no planning-time number is claimed (Figure 9b is a wall-clock result). Operator and decompression constants (t_process_op, t_decompress) are not published, so the cost model will use stated assumptions, labeled as such.
