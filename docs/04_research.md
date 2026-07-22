# Phase 13: Research Component

## Novel Contributions
1. **Confidence-driven knowledge-gap discovery**: rather than requiring manual audits, EKIP mines its own query log — every retrieval below a confidence threshold is logged as a candidate knowledge gap, turning normal usage into a continuous documentation-coverage signal.
2. **Cross-document contradiction detection as a retrieval-time side effect**: when the reasoning agent pulls chunks from more than one source document on the same topic, the contradiction agent is triggered opportunistically on that exact chunk set — avoiding the cost of an expensive all-pairs comparison across the whole corpus.
3. **Pluggable reasoning backend**: the LLM client is provider-agnostic (local via Ollama, or hosted), so the same multi-agent graph can run fully offline (data-sovereignty-sensitive orgs) or against a hosted frontier model, without changing agent logic.
4. **Graph-based multi-agent orchestration (LangGraph) for a governance workload**: most RAG demos stop at retrieval + answer; EKIP models the org's *knowledge governance* process itself (gap detection, contradiction detection, compliance checking) as first-class graph nodes with persisted execution traces (`agent_executions` table) for explainability/audit.

## Research Gap Addressed
Existing enterprise search and RAG tooling largely treats "answering questions" as the end goal. There is comparatively little open tooling that treats the *health of the knowledge base itself* (gaps, contradictions, compliance drift) as a first-class, continuously-measured output of normal usage rather than a separate audit project.

## Innovation Analysis
- Combining hybrid retrieval (vector + lexical) with a lightweight MMR-style rerank keeps the system CPU-deployable, which matters for orgs without GPU infrastructure or with strict data-residency requirements.
- Persisting every agent's input/output/latency (`agent_executions`) gives the platform an audit trail that most student RAG projects omit — directly addressing enterprise trust/compliance requirements rather than only the "answer quality" requirement.

## Future Scope
- Add a cross-encoder reranker for higher-precision retrieval on larger corpora.
- Fine-tune a small classifier for contradiction detection to reduce LLM calls at scale.
- Add streaming (SSE/websocket) answer generation in the UI.
- Add SSO/SAML for enterprise identity federation.
- Multi-modal ingestion (diagrams/flowcharts inside PDFs via vision models).
- Active-learning loop: resolved knowledge gaps auto-suggest a documentation template to close them.
