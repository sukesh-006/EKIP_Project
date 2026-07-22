"""
LangGraph orchestration for the query-time multi-agent pipeline.

Graph shape:

    START -> retrieval_agent -> reasoning_agent -> knowledge_gap_agent
                                                       |
                                          (conditional edge: are the
                                           retrieved chunks drawn from
                                           >1 document on this topic?)
                                                       |
                                    check_contradictions -> contradiction_agent -> END
                                    end                 -> END

Each node is wrapped so that its latency and success/failure status are
persisted to the `agent_executions` table (see docs/03_database_schema.sql),
giving the platform an auditable execution trace per query — this is what
the admin dashboard's "agent trace" view (Phase 14 resume talking point)
is built from.
"""
import logging
import time

from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session

from app.agents import contradiction_agent, knowledge_gap_agent, reasoning_agent, retrieval_agent
from app.agents.state import QueryState
from app.core.config import get_settings
from app.db import models

settings = get_settings()
logger = logging.getLogger("ekip.agents.graph")


def _wrap(agent_name: str, db: Session, query_id: str, fn):
    def node(state: QueryState) -> dict:
        start = time.perf_counter()
        status = "success"
        update: dict = {}
        try:
            update = fn(state)
        except Exception:
            logger.exception("Agent %s failed", agent_name)
            status = "failed"
        latency_ms = int((time.perf_counter() - start) * 1000)

        db.add(
            models.AgentExecution(
                query_id=query_id,
                agent_name=agent_name,
                input={"query": state.get("query")},
                output={k: v for k, v in update.items() if k != "trace"},
                status=status,
                latency_ms=latency_ms,
            )
        )
        db.flush()

        trace = list(state.get("trace", []))
        trace.append({"agent_name": agent_name, "status": status, "latency_ms": latency_ms})
        update["trace"] = trace
        return update

    return node


def _retrieval_fn(db: Session):
    def fn(state: QueryState) -> dict:
        chunks, confidence, expanded = retrieval_agent.retrieve(
            db, org_id=state["org_id"], query=state["query"], top_k=state.get("top_k")
        )
        return {"retrieved_chunks": chunks, "confidence_score": confidence, "expanded_queries": expanded}

    return fn


def _reasoning_fn():
    def fn(state: QueryState) -> dict:
        answer = reasoning_agent.reason(state["query"], state.get("retrieved_chunks", []))
        return {"answer": answer}

    return fn


def _gap_fn(db: Session, query_id: str):
    def fn(state: QueryState) -> dict:
        gap = knowledge_gap_agent.flag_if_gap(
            db,
            org_id=state["org_id"],
            query_id=query_id,
            query_text=state["query"],
            confidence=state.get("confidence_score", 0.0),
        )
        return {"knowledge_gap_flagged": gap is not None}

    return fn


def _contradiction_fn(db: Session):
    def fn(state: QueryState) -> dict:
        results = contradiction_agent.check_chunk_set_for_contradictions(
            db, org_id=state["org_id"], chunks=state.get("retrieved_chunks", [])
        )
        return {"contradiction_candidates": results}

    return fn


def _route_after_gap(state: QueryState) -> str:
    doc_ids = {c["document_id"] for c in state.get("retrieved_chunks", [])}
    return "check_contradictions" if len(doc_ids) > 1 else "end"


def build_query_graph(db: Session, query_id: str):
    graph = StateGraph(QueryState)
    graph.add_node("retrieval_agent", _wrap("RetrievalAgent", db, query_id, _retrieval_fn(db)))
    graph.add_node("reasoning_agent", _wrap("ReasoningAgent", db, query_id, _reasoning_fn()))
    graph.add_node("knowledge_gap_agent", _wrap("KnowledgeGapAgent", db, query_id, _gap_fn(db, query_id)))
    graph.add_node("contradiction_agent", _wrap("ContradictionAgent", db, query_id, _contradiction_fn(db)))

    graph.set_entry_point("retrieval_agent")
    graph.add_edge("retrieval_agent", "reasoning_agent")
    graph.add_edge("reasoning_agent", "knowledge_gap_agent")
    graph.add_conditional_edges(
        "knowledge_gap_agent",
        _route_after_gap,
        {"check_contradictions": "contradiction_agent", "end": END},
    )
    graph.add_edge("contradiction_agent", END)
    return graph.compile()


def run_query_pipeline(db: Session, org_id: str, user_id: str, query_text: str, top_k: int | None = None) -> tuple[models.Query, dict]:
    """Entry point used by the /search/query API route."""
    query_row = models.Query(org_id=org_id, user_id=user_id, query_text=query_text)
    db.add(query_row)
    db.flush()  # assign query_row.id

    graph = build_query_graph(db, query_row.id)
    initial_state: QueryState = {
        "org_id": org_id,
        "user_id": user_id,
        "query": query_text,
        "top_k": top_k or settings.RETRIEVAL_TOP_K,
        "trace": [],
    }
    final_state = graph.invoke(initial_state)

    query_row.answer = final_state.get("answer", "")
    query_row.confidence_score = final_state.get("confidence_score", 0.0)
    query_row.expanded_queries = {"queries": final_state.get("expanded_queries", [])}
    db.commit()
    db.refresh(query_row)

    return query_row, final_state
