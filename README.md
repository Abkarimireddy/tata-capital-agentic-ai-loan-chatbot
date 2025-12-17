# TATA CAPITAL – Agentic AI Loan Chatbot (BFSI)

This project is an Agentic AI-based conversational loan sales chatbot designed
for Tata Capital (NBFC) as part of Challenge II: BFSI.

The chatbot simulates a human-like personal loan sales journey using a Master
Agent that orchestrates multiple Worker AI agents.

---

##  Agentic AI Architecture

### 1. Master Agent (Orchestrator)
- Manages end-to-end customer conversation
- Decides which Worker Agent to trigger
- Controls conversation flow and closing

### 2. Worker Agents
**Sales Agent**
- Understands customer needs
- Suggests loan amount, tenure, EMI

**Verification Agent**
- Verifies customer KYC from dummy CRM
- Registers new customers if not found

**Underwriting Agent**
- Fetches mock credit score (out of 900)
- Instant approval if ≤ pre-approved limit
- Conditional approval if ≤ 2× limit (EMI ≤ 50% salary)
- Rejects low credit score or high risk

**Sanction Letter Agent**
- Generates automated PDF loan sanction letter

---

##  Assumptions & Mock Systems
- Synthetic customer data (10+ users)
- Dummy CRM server using CSV
- Mock credit bureau logic
- Simulated salary slip verification
- Offer mart with pre-approved limits

---

## Tech Stack
- Python (Flask)
- Agent-based AI orchestration
- HTML/CSS/JS chatbot UI
- CSV as mock database
- ReportLab for PDF generation

---

##  How to Run Locally

```bash
pip install -r requirements.txt
python app.py
