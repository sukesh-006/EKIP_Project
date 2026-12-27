# EKIP — Presentation Demo Script

5 sample documents + the exact queries to run, mapped to what each one is
*designed* to trigger. Nothing here is random — each document was written
with a specific agent in mind, so every demo step has a predictable,
explainable result.

---

## 0. Upload order

Upload all 5 in this order (Document Upload page). Wait for each to hit
`indexed` status before uploading the next:

1. `01_Employee_Leave_Policy.docx`
2. `02_Remote_Work_Policy.docx`
3. `03_Data_Protection_Regulation.docx`
4. `04_IT_Data_Handling_Policy.docx`
5. `05_Expense_Reimbursement_SOP.docx`

---

## 1. Knowledge Search (RAG + citations) — Retrieval + Reasoning Agents

Ask these on the **Knowledge Search** page:

| Query | Expected answer source | What it proves |
|---|---|---|
| "How many days of annual leave do employees get?" | Leave Policy → 18 days | Clean single-document RAG retrieval with citation |
| "How much notice do I need to give before taking leave?" | Leave Policy → 5 working days | Precise fact extraction, not just keyword match |
| "What's the reimbursement limit for hotel stays on business trips?" | Expense SOP → $180/night | Cross-document — proves it picked the *right* doc out of 5 |
| "What happens if my data breach isn't reported in time?" | Data Protection Regulation → 72-hour notification | Regulatory/compliance-flavored question, still grounded |

**Talking point while it answers:** point at the colored trace strip — "this shows exactly which agents ran and how long each took. Retrieval hit Qdrant and Postgres, then Reasoning called the LLM — this whole pipeline is logged to the audit table for every single query."

---

## 2. Contradiction Detection — Contradiction Agent

Go to **Contradiction Center** → select:
- Document A: `Employee Leave Policy`
- Document B: `Remote Work Policy`

**Expected finding:** the two policies state different annual leave entitlements — **18 days** (Leave Policy) vs **15 days** (Remote Work Policy) — and different notice periods — **5 working days** vs **2 working days**. The agent should surface this as a contradiction with a severity rating.

**Talking point:** "This is the kind of inconsistency that normally only surfaces during an HR audit, months after someone's already been given the wrong entitlement. Here it's caught automatically the moment both documents exist in the system."

---

## 3. Compliance Check — Compliance Agent

Go to **Compliance Center** → select:
- Policy document: `IT Data Handling Policy`
- Regulation document: `Data Protection Regulation`

**Expected findings** (the policy doc was written to fall short in exactly these ways):
1. **Retention mismatch** — policy retains customer data for 36 months; regulation caps it at 24 months.
2. **Missing breach notification clause** — regulation requires 72-hour notification; the policy doesn't mention a timeline at all.
3. **Consent model mismatch** — regulation requires opt-in consent for marketing; the policy uses opt-out-by-default.
4. **Vague response SLA** — regulation requires a 30-day response to data requests; the policy says "a reasonable timeframe."

**Talking point:** "This isn't a keyword diff — it's reasoning about whether one document's commitments actually satisfy another's requirements, which is what a compliance officer does manually today."

---

## 4. Knowledge Gap Detection — Knowledge Gap Agent

Go to **Knowledge Search** and ask something **not covered by any uploaded document**, e.g.:

> "What is the company's policy on international travel insurance?"

**Expected result:** low-confidence answer (or "couldn't find this"), and a new entry should appear on the **Knowledge Gap Center** page logging this exact topic as an open gap.

**Talking point:** "The system doesn't just fail silently on questions it can't answer — every low-confidence query becomes a data point telling the org what documentation is missing."

---

## 5. Summarization + Report Generation

- On the **Report Center** page, generate an **Executive** report — it pulls together document counts, open gaps, and open contradictions into a downloadable PDF.
- (Optional, via API/Swagger at `/docs` if you want to show it live) call `POST /api/ai/summarize` on the Expense SOP with `summary_type: "compliance"` to show the same document summarized differently depending on audience.

---

## Suggested presentation flow (≈6–8 minutes)

1. **Upload** the Leave Policy live → show status flip to `indexed` (~20s)
2. **Ask** 2 quick factual questions → point at citations + trace strip (~1 min)
3. **Contradiction check** between Leave Policy and Remote Work Policy → this is usually the "wow" moment (~1 min)
4. **Compliance check** between IT Data Policy and the Regulation reference → walk through 1–2 of the 4 findings (~1.5 min)
5. **Ask an uncovered question** → show it logging a knowledge gap (~1 min)
6. **Admin Panel** → show the audit log and agent execution trace to close on the "auditable by design" pitch (~1 min)

If you're short on time, cut step 6 and lean on the trace strip you already showed in step 2 — it makes the same point.
