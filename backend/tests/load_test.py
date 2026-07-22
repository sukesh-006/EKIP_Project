"""
Load test starting point (Phase 12). Run with:
    locust -f tests/load_test.py --host http://localhost:8000

This is a starting point for load-testing, not a verified benchmark — actual
throughput at 1,000 concurrent users depends on your Postgres/Qdrant sizing,
LLM backend latency, and hardware. Point Locust at a staging deployment
(not this sandbox) to get real numbers, and tune RETRIEVAL_TOP_K / worker
count / DB connection pool size based on results.
"""
import random

from locust import HttpUser, between, task

SAMPLE_QUERIES = [
    "What is our remote work policy?",
    "How many days of annual leave do employees get?",
    "What is the expense reimbursement process?",
    "What are the data retention requirements?",
]


class EKIPUser(HttpUser):
    wait_time = between(1, 3)
    token = None

    def on_start(self):
        resp = self.client.post(
            "/api/auth/login",
            data={"username": "admin@acme.example.com", "password": "supersecret123"},
        )
        if resp.status_code == 200:
            self.token = resp.json()["access_token"]

    def _auth_headers(self):
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    @task(3)
    def search_query(self):
        self.client.post(
            "/api/search/query",
            json={"query": random.choice(SAMPLE_QUERIES)},
            headers=self._auth_headers(),
        )

    @task(1)
    def list_documents(self):
        self.client.get("/api/documents", headers=self._auth_headers())

    @task(1)
    def health_check(self):
        self.client.get("/health")
