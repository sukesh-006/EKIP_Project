"""
Tests for agent business logic that doesn't require the LLM/vector stack.
"""
from app.agents import admin_agent, knowledge_gap_agent
from app.agents.contradiction_agent import _candidate_pairs
from app.db import models


def _make_org_and_query(db_session):
    org = models.Organization(name="TestOrg")
    db_session.add(org)
    db_session.flush()
    query = models.Query(org_id=org.id, query_text="What is our leave policy?")
    db_session.add(query)
    db_session.flush()
    return org, query


def test_flag_if_gap_creates_record_below_threshold(db_session):
    org, query = _make_org_and_query(db_session)
    gap = knowledge_gap_agent.flag_if_gap(db_session, org.id, query.id, query.query_text, confidence=0.1)
    db_session.commit()
    assert gap is not None
    assert gap.status == "open"

    reloaded = db_session.query(models.KnowledgeGap).filter(models.KnowledgeGap.org_id == org.id).all()
    assert len(reloaded) == 1


def test_flag_if_gap_skips_high_confidence(db_session):
    org, query = _make_org_and_query(db_session)
    gap = knowledge_gap_agent.flag_if_gap(db_session, org.id, query.id, query.query_text, confidence=0.95)
    assert gap is None


def test_admin_analytics_summary_empty_org(db_session):
    org = models.Organization(name="EmptyOrg")
    db_session.add(org)
    db_session.flush()

    summary = admin_agent.get_analytics_summary(db_session, org.id)
    assert summary["total_documents"] == 0
    assert summary["total_queries"] == 0
    assert summary["avg_confidence"] == 0.0
    assert summary["open_knowledge_gaps"] == 0


def test_candidate_pairs_ranks_by_keyword_overlap():
    class FakeChunk:
        def __init__(self, id_, content):
            self.id = id_
            self.content = content

    chunks_a = [FakeChunk("a1", "Employees must submit expense reports within thirty days")]
    chunks_b = [
        FakeChunk("b1", "Completely unrelated content about office plants"),
        FakeChunk("b2", "Expense reports submission deadline is fifteen days for employees"),
    ]
    pairs = _candidate_pairs(chunks_a, chunks_b, max_pairs=5)
    assert len(pairs) >= 1
    # the higher-keyword-overlap pair (b2, sharing "expense/reports/employees")
    # should be ranked ahead of the unrelated pair (b1)
    assert pairs[0][1].id == "b2"
