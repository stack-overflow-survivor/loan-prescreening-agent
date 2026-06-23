---
title: Loan Application Pre-Screening Agent
emoji: 🏦
colorFrom: green
colorTo: blue
sdk: gradio
sdk_version: 5.9.1
app_file: app.py
pinned: false
license: mit
short_description: AI loan pre-screening with automated underwriting decisions
python_version: "3.10"
---

# 🏦 Loan Application Pre-Screening Agent

> 🔗 **[Live n8n Workflow](https://aravind5.app.n8n.cloud/workflow/v96hzBwdCEBYBOvd)**

An AI-powered loan underwriting automation built on **n8n** and **GPT-4o-mini**. Applicants submit a loan form, the agent pulls credit data, calculates financial ratios, verifies employment, runs AI risk scoring, and delivers an instant underwriting decision — auto-approving clean cases, auto-denying disqualified applicants, and routing borderline cases to a human underwriter with a pre-written risk brief.

---

## What It Does

| Stage | Action |
|---|---|
| 1 | Applicant submits loan form via webhook |
| 2 | Agent pulls credit score via bureau API |
| 3 | Calculates Debt-to-Income (DTI) and loan-to-income ratios |
| 4 | Checks employment verification (tenure, stability, type) |
| 5 | Runs AI risk scoring via GPT-4o-mini |
| 6 | Generates a written underwriting summary |
| 7 | Auto-approves / auto-denies simple cases; routes edge cases to human underwriter |

---

## Decision Logic

```
AUTO-APPROVE  →  Credit ≥ 680  AND  DTI ≤ 36%  AND  Stable employment ≥ 1yr  AND  LTI ≤ 4×
AUTO-DENY     →  Credit < 580  OR   DTI > 55%  OR   (Credit < 620 AND DTI > 45%)
HUMAN_REVIEW  →  All other cases (borderline DTI, self-employed, complex loan types)
```

---

## n8n Workflow Architecture

```mermaid
flowchart TD
    A[📥 Webhook Trigger\nLoan Form Submitted] --> B[🔍 HTTP Request\nCredit Bureau API]
    B --> C[⚙️ Code Node\nDTI + Ratio Calculation]
    C --> D[🏢 HTTP Request\nEmployment Verification API]
    D --> E[🤖 OpenAI Node\nGPT-4o-mini Risk Scoring]
    E --> F{🔀 Switch Node\nDecision Router}

    F -->|APPROVED| G[✅ Email Applicant\nApproval Notice]
    F -->|DENIED| H[❌ Email Applicant\nAdverse Action Notice]
    F -->|HUMAN_REVIEW| I[👤 Slack Alert\nUnderwriter + Risk Brief]

    G --> J[📊 CRM Update\nHubSpot / Salesforce]
    H --> J
    I --> J

    J --> K[📋 Google Sheets\nCompliance Log]
    K --> L[🔁 Respond to Webhook\nReturn JSON Decision]

    style A fill:#1e3a5f,color:#bfdbfe,stroke:#3b82f6
    style E fill:#2d1b69,color:#d8b4fe,stroke:#8b5cf6
    style F fill:#1a2e1a,color:#86efac,stroke:#22c55e
    style G fill:#14311a,color:#86efac,stroke:#22c55e
    style H fill:#3b1111,color:#fca5a5,stroke:#ef4444
    style I fill:#3b2f00,color:#fde047,stroke:#eab308
    style L fill:#1e3a5f,color:#bfdbfe,stroke:#3b82f6
```

---

## n8n Nodes Used

- **Webhook** — Entry point, receives POST with full application payload
- **HTTP Request** — Credit bureau API call (Experian/Equifax/TransUnion)
- **Code (JavaScript)** — DTI calculation, ratio math, data normalization
- **HTTP Request** — Employment verification (Argyle / The Work Number)
- **OpenAI** — GPT-4o-mini structured JSON risk scoring
- **Switch / IF** — Routes to approve / deny / review branches
- **Gmail / SendGrid** — Applicant notification emails
- **Slack** — Underwriter alert with attached risk brief
- **Google Sheets** — Compliance logging
- **HubSpot / Salesforce** — CRM record update
- **Respond to Webhook** — Returns JSON decision to caller

---

## Setup Instructions

### 1. Clone / Deploy to Hugging Face Spaces

```bash
# Option A: Deploy directly via HF Hub
huggingface-cli repo create loan-prescreening-agent --type space --sdk gradio

git clone https://huggingface.co/spaces/YOUR_USERNAME/loan-prescreening-agent
cd loan-prescreening-agent
# Copy app.py, requirements.txt, README.md
git add . && git commit -m "Initial deploy" && git push
```

### 2. Set the Secret in HF Spaces

Go to your Space → **Settings** → **Repository secrets** and add:

| Secret Name | Description |
|---|---|
| `OPENAI_API_KEY` | Your OpenAI API key (`sk-...`) — used by the Screen Application tab |

The app reads `os.environ.get("OPENAI_API_KEY", "")` as a fallback when no key is entered in the UI. Setting this secret enables the Space to work without manual key entry.

### 3. Run Locally

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="sk-your-key-here"
python app.py
# Opens at http://localhost:7860
```

---

## App Tabs

### 🏦 Live Demo
Five pre-computed applicant scenarios covering the full decision spectrum — no API key needed. Scenarios include:
- **Sarah Mitchell** — AUTO-APPROVED (mortgage, excellent profile)
- **Marcus Johnson** — AUTO-DENIED (high DTI, subprime credit, gig income)
- **Priya Patel** — HUMAN REVIEW (borderline DTI, self-employed)
- **James O'Brien** — AUTO-APPROVED (stable government employment)
- **Linda Chen** — AUTO-APPROVED (premium profile, priority processing)

### 📋 Screen Application
Live AI underwriting form. Enter any applicant's details and an OpenAI API key to get a real-time GPT-4o-mini underwriting decision with full risk scorecard.

### ⚙️ How It Works
Visual explanation of the n8n workflow pipeline, decision logic, and the nodes used to build the automation.

---

## AI Output Schema

The `screen_application()` function calls GPT-4o-mini and expects this JSON structure:

```json
{
  "decision": "APPROVED|DENIED|HUMAN_REVIEW",
  "risk_score": 0,
  "risk_level": "LOW|MEDIUM|HIGH|VERY_HIGH",
  "dti_ratio": 28.5,
  "dti_assessment": "Excellent|Good|Borderline|High|Very High",
  "credit_rating": "Excellent|Good|Fair|Poor|Very Poor",
  "employment_stability": "Very Stable|Stable|Moderate|Unstable",
  "loan_to_income_ratio": 2.63,
  "underwriting_summary": "2-3 sentence professional summary.",
  "key_factors": ["factor 1", "factor 2", "factor 3"],
  "next_steps": ["step 1", "step 2"],
  "interest_rate_estimate": "6.25% - 6.75%",
  "underwriter_notes": "Notes for human underwriter if HUMAN_REVIEW, else empty string"
}
```

---

## Disclaimer

This application is for **demonstration purposes only**. It does not constitute financial advice, a credit decision, or a binding loan offer. All AI-generated underwriting summaries are illustrative examples of automation patterns and should not be used for actual lending decisions without human oversight and regulatory compliance review.

---

## License

MIT — See [LICENSE](LICENSE) for details.
