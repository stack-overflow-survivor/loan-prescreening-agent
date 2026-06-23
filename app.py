import gradio as gr
import json
import os
from openai import OpenAI

# ---------------------------------------------------------------------------
# Pre-computed demo scenarios (Tab 1 — no API key required)
# ---------------------------------------------------------------------------

DEMO_SCENARIOS = [
    {
        "name": "Sarah Mitchell",
        "loan_amount": 250000,
        "income": 95000,
        "credit_score": 780,
        "dti": 28.0,
        "employment_type": "Full-time",
        "years_employed": 4,
        "loan_purpose": "Mortgage",
        "job_title": "Software Engineer",
        "decision": "APPROVED",
        "risk_score": 18,
        "risk_level": "LOW",
        "dti_ratio": 28.0,
        "dti_assessment": "Good",
        "credit_rating": "Excellent",
        "employment_stability": "Very Stable",
        "loan_to_income_ratio": 2.63,
        "underwriting_summary": (
            "Sarah Mitchell presents an excellent credit profile with a 780 FICO score and a "
            "conservative 28% debt-to-income ratio well within conventional mortgage guidelines. "
            "Her stable 4-year tenure as a Software Engineer provides strong income continuity, "
            "and the requested loan-to-income ratio of 2.63x is comfortably within standard "
            "underwriting thresholds."
        ),
        "key_factors": [
            "Excellent credit score (780) — well above conventional threshold",
            "Low DTI (28%) — comfortably below 43% conventional limit",
            "Stable full-time employment — 4 years in same role",
        ],
        "next_steps": [
            "Proceed to formal mortgage application and income verification",
            "Order property appraisal and title search",
        ],
        "interest_rate_estimate": "6.25% - 6.75%",
        "underwriter_notes": "",
    },
    {
        "name": "Marcus Johnson",
        "loan_amount": 35000,
        "income": 42000,
        "credit_score": 590,
        "dti": 58.0,
        "employment_type": "Gig",
        "years_employed": 0.67,
        "loan_purpose": "Personal",
        "job_title": "Gig Worker",
        "decision": "DENIED",
        "risk_score": 87,
        "risk_level": "VERY_HIGH",
        "dti_ratio": 58.0,
        "dti_assessment": "Very High",
        "credit_rating": "Poor",
        "employment_stability": "Unstable",
        "loan_to_income_ratio": 0.83,
        "underwriting_summary": (
            "Marcus Johnson's application presents multiple compounding risk factors that preclude "
            "approval under current underwriting guidelines. A 590 FICO score falls into subprime "
            "territory, and a 58% DTI significantly exceeds the 43% maximum for conventional loans. "
            "Gig-economy income with only 8 months of history provides insufficient stability to "
            "support this debt obligation."
        ),
        "key_factors": [
            "Subprime credit score (590) — below minimum 620 threshold",
            "Very high DTI (58%) — exceeds 43% conventional limit by 15 points",
            "Unstable gig income — only 8 months of employment history",
        ],
        "next_steps": [
            "Application denied — send adverse action notice within 30 days",
            "Recommend credit counseling and DTI reduction before reapplying",
        ],
        "interest_rate_estimate": "N/A — Not eligible",
        "underwriter_notes": "",
    },
    {
        "name": "Priya Patel",
        "loan_amount": 180000,
        "income": 128000,
        "credit_score": 710,
        "dti": 41.0,
        "employment_type": "Self-employed",
        "years_employed": 3,
        "loan_purpose": "Business",
        "job_title": "Self-employed Business Owner",
        "decision": "HUMAN_REVIEW",
        "risk_score": 52,
        "risk_level": "MEDIUM",
        "dti_ratio": 41.0,
        "dti_assessment": "Borderline",
        "credit_rating": "Good",
        "employment_stability": "Moderate",
        "loan_to_income_ratio": 1.41,
        "underwriting_summary": (
            "Priya Patel presents a mixed risk profile requiring human underwriter review. "
            "Her 710 credit score meets conventional thresholds and income of $128,000 supports "
            "the loan amount, but a 41% DTI sits near the conventional 43% ceiling. "
            "Self-employment income requires 2-year tax return verification, and business loan "
            "purpose adds complexity that automated decisioning cannot fully evaluate."
        ),
        "key_factors": [
            "Good credit score (710) — meets conventional threshold",
            "Borderline DTI (41%) — approaching 43% conventional ceiling",
            "Self-employed income — requires additional documentation and 2-year tax returns",
        ],
        "next_steps": [
            "Route to senior underwriter for manual review",
            "Request 2 years of personal and business tax returns, P&L statements",
        ],
        "interest_rate_estimate": "7.50% - 8.25% (pending review)",
        "underwriter_notes": (
            "Verify income stability across 2022–2024 tax returns. Check for income volatility "
            "year-over-year. Confirm business viability and existing business debt obligations. "
            "DTI may be reducible if business expenses offset personal income correctly."
        ),
    },
    {
        "name": "James O'Brien",
        "loan_amount": 15000,
        "income": 67000,
        "credit_score": 740,
        "dti": 32.0,
        "employment_type": "Full-time",
        "years_employed": 6,
        "loan_purpose": "Auto",
        "job_title": "Teacher",
        "decision": "APPROVED",
        "risk_score": 22,
        "risk_level": "LOW",
        "dti_ratio": 32.0,
        "dti_assessment": "Good",
        "credit_rating": "Excellent",
        "employment_stability": "Very Stable",
        "loan_to_income_ratio": 0.22,
        "underwriting_summary": (
            "James O'Brien demonstrates a strong auto loan profile anchored by 6 years of stable "
            "government employment as a teacher, providing exceptional income continuity and job "
            "security. His 740 FICO score and 32% DTI are both well within approval thresholds, "
            "and the $15,000 loan represents only 22% of annual income — a very manageable obligation."
        ),
        "key_factors": [
            "Strong credit score (740) — well-qualified borrower",
            "Stable government employment — 6-year teacher tenure provides security",
            "Low loan-to-income ratio (0.22x) — minimal debt burden relative to earnings",
        ],
        "next_steps": [
            "Proceed to auto loan funding — verify vehicle details and VIN",
            "Issue approval letter with rate lock for 30 days",
        ],
        "interest_rate_estimate": "5.49% - 5.99%",
        "underwriter_notes": "",
    },
    {
        "name": "Linda Chen",
        "loan_amount": 420000,
        "income": 175000,
        "credit_score": 815,
        "dti": 22.0,
        "employment_type": "Full-time",
        "years_employed": 9,
        "loan_purpose": "Mortgage",
        "job_title": "VP Finance",
        "decision": "APPROVED",
        "risk_score": 8,
        "risk_level": "LOW",
        "dti_ratio": 22.0,
        "dti_assessment": "Excellent",
        "credit_rating": "Excellent",
        "employment_stability": "Very Stable",
        "loan_to_income_ratio": 2.40,
        "underwriting_summary": (
            "Linda Chen represents a premium mortgage applicant with an 815 FICO score placing her "
            "in the top tier of creditworthiness. An exceptionally low 22% DTI and 9-year executive "
            "tenure as VP of Finance demonstrates sustained high-income stability. The $420,000 "
            "mortgage at 2.4x income is highly conservative — this application qualifies for "
            "priority processing and preferred rate tiers."
        ),
        "key_factors": [
            "Premium credit score (815) — top-tier borrower, qualifies for best rates",
            "Excellent DTI (22%) — far below any threshold, significant financial cushion",
            "Executive-level tenure (9 years, VP Finance) — exceptional income stability",
        ],
        "next_steps": [
            "Fast-track approval — flag for priority processing queue",
            "Offer preferred rate tier and jumbo loan options if needed",
        ],
        "interest_rate_estimate": "5.875% - 6.125%",
        "underwriter_notes": "",
    },
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_decision_style(decision: str) -> dict:
    styles = {
        "APPROVED": {
            "bg": "rgba(34,197,94,0.15)",
            "border": "rgba(34,197,94,0.4)",
            "text": "#86efac",
            "badge_bg": "rgba(34,197,94,0.25)",
            "badge_text": "#86efac",
            "label": "AUTO-APPROVED ✅",
        },
        "DENIED": {
            "bg": "rgba(239,68,68,0.18)",
            "border": "rgba(239,68,68,0.4)",
            "text": "#fca5a5",
            "badge_bg": "rgba(239,68,68,0.25)",
            "badge_text": "#fca5a5",
            "label": "AUTO-DENIED ❌",
        },
        "HUMAN_REVIEW": {
            "bg": "rgba(234,179,8,0.15)",
            "border": "rgba(234,179,8,0.4)",
            "text": "#fde047",
            "badge_bg": "rgba(234,179,8,0.2)",
            "badge_text": "#fde047",
            "label": "HUMAN REVIEW 👤",
        },
    }
    return styles.get(decision, styles["HUMAN_REVIEW"])


def risk_score_color(score: int) -> str:
    if score <= 25:
        return "#86efac"
    elif score <= 50:
        return "#fde047"
    elif score <= 75:
        return "#fb923c"
    else:
        return "#fca5a5"


def render_scenario_card(scenario: dict) -> str:
    s = get_decision_style(scenario["decision"])
    rs_color = risk_score_color(scenario["risk_score"])

    key_factors_html = "".join(
        f'<li style="color:#e2e8f0;margin-bottom:4px;">{f}</li>'
        for f in scenario["key_factors"]
    )
    next_steps_html = "".join(
        f'<li style="color:#bfdbfe;margin-bottom:4px;">{step}</li>'
        for step in scenario["next_steps"]
    )

    underwriter_block = ""
    if scenario.get("underwriter_notes"):
        underwriter_block = f"""
        <div style="background:rgba(234,179,8,0.1);border:1px solid rgba(234,179,8,0.3);
                    border-radius:8px;padding:14px;margin-top:12px;">
          <div style="color:#fde047;font-weight:600;font-size:13px;margin-bottom:6px;">
            📋 Underwriter Notes
          </div>
          <div style="color:#fef9c3;font-size:13px;line-height:1.6;">
            {scenario["underwriter_notes"]}
          </div>
        </div>
        """

    card = f"""
    <div style="background:{s['bg']};border:1px solid {s['border']};border-radius:12px;
                padding:20px;margin-bottom:16px;">

      <!-- Header -->
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;
                  flex-wrap:wrap;gap:10px;">
        <div>
          <div style="color:#e2e8f0;font-size:20px;font-weight:700;">{scenario["name"]}</div>
          <div style="color:#94a3b8;font-size:13px;margin-top:2px;">
            {scenario["loan_purpose"]} Loan · ${scenario["loan_amount"]:,} · {scenario["employment_type"]} ({scenario["years_employed"]} yrs)
          </div>
        </div>
        <div style="background:{s['badge_bg']};border:1px solid {s['border']};
                    border-radius:20px;padding:6px 16px;
                    color:{s['badge_text']};font-weight:700;font-size:14px;white-space:nowrap;">
          {s['label']}
        </div>
      </div>

      <!-- Scorecard -->
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-bottom:16px;">
        <div style="background:rgba(15,23,42,0.5);border-radius:8px;padding:12px;text-align:center;">
          <div style="color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;">Credit Score</div>
          <div style="color:#e2e8f0;font-size:22px;font-weight:700;margin:4px 0;">{scenario["credit_score"]}</div>
          <div style="color:#bbf7d0;font-size:12px;">{scenario["credit_rating"]}</div>
        </div>
        <div style="background:rgba(15,23,42,0.5);border-radius:8px;padding:12px;text-align:center;">
          <div style="color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;">DTI Ratio</div>
          <div style="color:#e2e8f0;font-size:22px;font-weight:700;margin:4px 0;">{scenario["dti"]:.1f}%</div>
          <div style="color:#bbf7d0;font-size:12px;">{scenario["dti_assessment"]}</div>
        </div>
        <div style="background:rgba(15,23,42,0.5);border-radius:8px;padding:12px;text-align:center;">
          <div style="color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;">Employment</div>
          <div style="color:#e2e8f0;font-size:14px;font-weight:700;margin:4px 0;">{scenario["employment_type"]}</div>
          <div style="color:#bbf7d0;font-size:12px;">{scenario["employment_stability"]}</div>
        </div>
        <div style="background:rgba(15,23,42,0.5);border-radius:8px;padding:12px;text-align:center;">
          <div style="color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;">Risk Score</div>
          <div style="color:{rs_color};font-size:22px;font-weight:700;margin:4px 0;">{scenario["risk_score"]}/100</div>
          <div style="color:#bbf7d0;font-size:12px;">{scenario["risk_level"].replace("_"," ")}</div>
        </div>
        <div style="background:rgba(15,23,42,0.5);border-radius:8px;padding:12px;text-align:center;">
          <div style="color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;">Rate Estimate</div>
          <div style="color:#bfdbfe;font-size:13px;font-weight:700;margin:4px 0;">{scenario["interest_rate_estimate"]}</div>
          <div style="color:#94a3b8;font-size:11px;">If approved</div>
        </div>
      </div>

      <!-- AI Summary -->
      <div style="background:rgba(15,23,42,0.5);border-radius:8px;padding:14px;margin-bottom:12px;">
        <div style="color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;">
          🤖 AI Underwriting Summary
        </div>
        <div style="color:#e2e8f0;font-size:14px;line-height:1.7;">
          {scenario["underwriting_summary"]}
        </div>
      </div>

      <!-- Key Factors + Next Steps -->
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
        <div style="background:rgba(15,23,42,0.5);border-radius:8px;padding:14px;">
          <div style="color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;">
            ⚖️ Key Decision Factors
          </div>
          <ul style="margin:0;padding-left:18px;">{key_factors_html}</ul>
        </div>
        <div style="background:rgba(15,23,42,0.5);border-radius:8px;padding:14px;">
          <div style="color:#94a3b8;font-size:11px;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;">
            🔜 Next Steps
          </div>
          <ul style="margin:0;padding-left:18px;">{next_steps_html}</ul>
        </div>
      </div>

      {underwriter_block}
    </div>
    """
    return card


def build_demo_html() -> str:
    all_cards = "".join(render_scenario_card(s) for s in DEMO_SCENARIOS)
    return f"""
    <div style="max-width:900px;margin:0 auto;">
      <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.3);
                  border-radius:12px;padding:16px;margin-bottom:20px;">
        <div style="color:#bfdbfe;font-size:14px;line-height:1.6;">
          <strong style="color:#e2e8f0;">5 pre-computed scenarios</strong> — no API key required.
          These illustrate the full range of automated decisions: auto-approval, auto-denial, and
          edge cases routed to a human underwriter with a pre-written risk brief.
        </div>
      </div>
      {all_cards}
    </div>
    """


# ---------------------------------------------------------------------------
# Screen Application (Tab 2)
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are an expert mortgage and loan underwriting AI for a financial institution.
Analyze the loan application and return ONLY valid JSON with no markdown fences, no commentary.
Return exactly this structure:
{
  "decision": "APPROVED|DENIED|HUMAN_REVIEW",
  "risk_score": <integer 0-100>,
  "risk_level": "LOW|MEDIUM|HIGH|VERY_HIGH",
  "dti_ratio": <float percentage>,
  "dti_assessment": "Excellent|Good|Borderline|High|Very High",
  "credit_rating": "Excellent|Good|Fair|Poor|Very Poor",
  "employment_stability": "Very Stable|Stable|Moderate|Unstable",
  "loan_to_income_ratio": <float>,
  "underwriting_summary": "2-3 sentence professional summary",
  "key_factors": ["factor 1", "factor 2", "factor 3"],
  "next_steps": ["step 1", "step 2"],
  "interest_rate_estimate": "X.XX% - X.XX%",
  "underwriter_notes": "Notes for human underwriter if HUMAN_REVIEW, else empty string"
}

Underwriting guidelines:
- DTI > 43%: flag as high risk; > 50%: likely denial
- Credit score < 580: very poor; 580-619: poor; 620-679: fair; 680-739: good; 740+: excellent
- Gig/part-time < 1 year: unstable; Self-employed < 2 years: moderate
- Loan-to-income > 5x: flag for review
- AUTO-APPROVE if: credit >= 680, DTI <= 36%, stable employment >= 1 yr, loan-to-income <= 4x
- AUTO-DENY if: credit < 580, or DTI > 55%, or (credit < 620 AND DTI > 45%)
- HUMAN_REVIEW for all other cases"""


def screen_application(
    applicant_name,
    loan_amount,
    annual_income,
    credit_score,
    monthly_debt,
    employment_type,
    years_employed,
    loan_purpose,
    api_key,
):
    api_key = api_key.strip() if api_key else os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        return """
        <div style="background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);
                    border-radius:10px;padding:20px;">
          <div style="color:#fca5a5;font-size:16px;font-weight:600;">⚠️ API Key Required</div>
          <div style="color:#e2e8f0;margin-top:8px;">
            Please enter your OpenAI API key in the field above to screen a live application.
            Use the <strong style="color:#bfdbfe;">🏦 Live Demo</strong> tab to explore
            pre-computed scenarios without an API key.
          </div>
        </div>
        """

    if not applicant_name or not loan_amount or not annual_income or not credit_score:
        return """
        <div style="background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);
                    border-radius:10px;padding:20px;">
          <div style="color:#fca5a5;font-size:16px;font-weight:600;">⚠️ Missing Fields</div>
          <div style="color:#e2e8f0;margin-top:8px;">
            Please fill in all required fields: Applicant Name, Loan Amount, Annual Income,
            and Credit Score.
          </div>
        </div>
        """

    try:
        loan_amount = float(loan_amount)
        annual_income = float(annual_income)
        credit_score = int(credit_score)
        monthly_debt = float(monthly_debt) if monthly_debt else 0
        years_employed = float(years_employed) if years_employed else 0
    except (ValueError, TypeError):
        return """
        <div style="background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);
                    border-radius:10px;padding:20px;">
          <div style="color:#fca5a5;font-size:16px;font-weight:600;">⚠️ Invalid Input</div>
          <div style="color:#e2e8f0;margin-top:8px;">
            Please ensure all numeric fields contain valid numbers.
          </div>
        </div>
        """

    monthly_income = annual_income / 12
    dti_ratio = (monthly_debt / monthly_income * 100) if monthly_income > 0 else 0
    loan_to_income = loan_amount / annual_income if annual_income > 0 else 0

    user_message = f"""
Loan Application Details:
- Applicant: {applicant_name}
- Loan Amount: ${loan_amount:,.0f}
- Loan Purpose: {loan_purpose}
- Annual Income: ${annual_income:,.0f}
- Monthly Income: ${monthly_income:,.2f}
- Monthly Debt Payments: ${monthly_debt:,.2f}
- Calculated DTI Ratio: {dti_ratio:.1f}%
- Credit Score: {credit_score}
- Employment Type: {employment_type}
- Years Employed: {years_employed}
- Loan-to-Income Ratio: {loan_to_income:.2f}x

Provide your underwriting analysis as JSON only.
"""

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            temperature=0.1,
            max_tokens=800,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown fences if model adds them
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        result = json.loads(raw)
    except json.JSONDecodeError as e:
        return f"""
        <div style="background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);
                    border-radius:10px;padding:20px;">
          <div style="color:#fca5a5;font-size:16px;font-weight:600;">⚠️ Parse Error</div>
          <div style="color:#e2e8f0;margin-top:8px;">
            Could not parse AI response as JSON. Raw output:<br><pre style="color:#94a3b8;">{raw[:500]}</pre>
            Error: {e}
          </div>
        </div>
        """
    except Exception as e:
        return f"""
        <div style="background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);
                    border-radius:10px;padding:20px;">
          <div style="color:#fca5a5;font-size:16px;font-weight:600;">⚠️ API Error</div>
          <div style="color:#e2e8f0;margin-top:8px;">{str(e)}</div>
        </div>
        """

    # Build scenario dict compatible with render_scenario_card
    scenario = {
        "name": applicant_name,
        "loan_amount": loan_amount,
        "income": annual_income,
        "credit_score": credit_score,
        "dti": result.get("dti_ratio", dti_ratio),
        "employment_type": employment_type,
        "years_employed": years_employed,
        "loan_purpose": loan_purpose,
        "decision": result.get("decision", "HUMAN_REVIEW"),
        "risk_score": result.get("risk_score", 50),
        "risk_level": result.get("risk_level", "MEDIUM"),
        "dti_ratio": result.get("dti_ratio", dti_ratio),
        "dti_assessment": result.get("dti_assessment", "Borderline"),
        "credit_rating": result.get("credit_rating", "Fair"),
        "employment_stability": result.get("employment_stability", "Moderate"),
        "loan_to_income_ratio": result.get("loan_to_income_ratio", loan_to_income),
        "underwriting_summary": result.get("underwriting_summary", ""),
        "key_factors": result.get("key_factors", []),
        "next_steps": result.get("next_steps", []),
        "interest_rate_estimate": result.get("interest_rate_estimate", "N/A"),
        "underwriter_notes": result.get("underwriter_notes", ""),
    }

    return render_scenario_card(scenario)


# ---------------------------------------------------------------------------
# How It Works HTML (Tab 3)
# ---------------------------------------------------------------------------

HOW_IT_WORKS_HTML = """
<div style="max-width:860px;margin:0 auto;color:#e2e8f0;">

  <!-- Intro -->
  <div style="background:rgba(99,102,241,0.12);border:1px solid rgba(99,102,241,0.35);
              border-radius:12px;padding:20px;margin-bottom:24px;">
    <div style="color:#c7d2fe;font-size:18px;font-weight:700;margin-bottom:10px;">
      🏦 n8n Automation Architecture
    </div>
    <div style="color:#e2e8f0;font-size:14px;line-height:1.7;">
      The Loan Application Pre-Screening Agent is a fully automated n8n workflow that processes
      loan applications in real time — pulling credit data, calculating financial ratios, verifying
      employment, running AI risk scoring, and making an underwriting decision in seconds.
    </div>
  </div>

  <!-- Workflow Steps -->
  <div style="margin-bottom:24px;">
    <div style="color:#bfdbfe;font-size:16px;font-weight:700;margin-bottom:14px;">
      ⚡ Workflow Pipeline (7 Stages)
    </div>

    <div style="display:grid;gap:10px;">

      <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.25);
                  border-radius:10px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
        <div style="background:rgba(99,102,241,0.3);border-radius:50%;width:32px;height:32px;
                    display:flex;align-items:center;justify-content:center;flex-shrink:0;
                    color:#c7d2fe;font-weight:700;font-size:14px;">1</div>
        <div>
          <div style="color:#c7d2fe;font-weight:600;margin-bottom:4px;">Webhook Trigger</div>
          <div style="color:#94a3b8;font-size:13px;line-height:1.6;">
            n8n exposes a webhook endpoint. When an applicant submits the loan form (from this
            Gradio UI or any other frontend), a POST request fires the workflow with the full
            application payload.
          </div>
        </div>
      </div>

      <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.25);
                  border-radius:10px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
        <div style="background:rgba(59,130,246,0.3);border-radius:50%;width:32px;height:32px;
                    display:flex;align-items:center;justify-content:center;flex-shrink:0;
                    color:#bfdbfe;font-weight:700;font-size:14px;">2</div>
        <div>
          <div style="color:#bfdbfe;font-weight:600;margin-bottom:4px;">Credit Score Pull</div>
          <div style="color:#94a3b8;font-size:13px;line-height:1.6;">
            An HTTP Request node calls the credit bureau API (Experian/Equifax/TransUnion) using
            the applicant's SSN and consent token. Returns FICO score, tradeline history, and
            derogatory marks.
          </div>
        </div>
      </div>

      <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.25);
                  border-radius:10px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
        <div style="background:rgba(16,185,129,0.25);border-radius:50%;width:32px;height:32px;
                    display:flex;align-items:center;justify-content:center;flex-shrink:0;
                    color:#bbf7d0;font-weight:700;font-size:14px;">3</div>
        <div>
          <div style="color:#bbf7d0;font-weight:600;margin-bottom:4px;">DTI Calculation</div>
          <div style="color:#94a3b8;font-size:13px;line-height:1.6;">
            A Code node computes the Debt-to-Income ratio: <code style="color:#bfdbfe;">DTI = (monthly_debt / monthly_income) × 100</code>.
            It also calculates loan-to-income ratio and monthly payment estimates using amortization
            formulas for the requested loan type and term.
          </div>
        </div>
      </div>

      <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.25);
                  border-radius:10px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
        <div style="background:rgba(234,179,8,0.2);border-radius:50%;width:32px;height:32px;
                    display:flex;align-items:center;justify-content:center;flex-shrink:0;
                    color:#fde047;font-weight:700;font-size:14px;">4</div>
        <div>
          <div style="color:#fde047;font-weight:600;margin-bottom:4px;">Employment Verification</div>
          <div style="color:#94a3b8;font-size:13px;line-height:1.6;">
            Calls an employment verification API (e.g., Argyle, Pinwheel, or The Work Number)
            to confirm employer, tenure, and income stability. Flags gig/self-employed income for
            additional documentation requirements.
          </div>
        </div>
      </div>

      <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.25);
                  border-radius:10px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
        <div style="background:rgba(168,85,247,0.25);border-radius:50%;width:32px;height:32px;
                    display:flex;align-items:center;justify-content:center;flex-shrink:0;
                    color:#d8b4fe;font-weight:700;font-size:14px;">5</div>
        <div>
          <div style="color:#d8b4fe;font-weight:600;margin-bottom:4px;">AI Risk Scoring (GPT-4o-mini)</div>
          <div style="color:#94a3b8;font-size:13px;line-height:1.6;">
            An OpenAI node sends all gathered data to GPT-4o-mini with a structured underwriting
            prompt. The model returns a JSON risk assessment: 0–100 risk score, risk level,
            decision recommendation, interest rate estimate, and a written underwriting summary.
          </div>
        </div>
      </div>

      <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.25);
                  border-radius:10px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
        <div style="background:rgba(239,68,68,0.2);border-radius:50%;width:32px;height:32px;
                    display:flex;align-items:center;justify-content:center;flex-shrink:0;
                    color:#fca5a5;font-weight:700;font-size:14px;">6</div>
        <div>
          <div style="color:#fca5a5;font-weight:600;margin-bottom:4px;">Decision Router (IF Node)</div>
          <div style="color:#94a3b8;font-size:13px;line-height:1.6;">
            A Switch/IF node routes based on the AI decision: <strong style="color:#86efac;">APPROVED</strong>
            → email applicant + CRM update; <strong style="color:#fca5a5;">DENIED</strong> → adverse
            action notice; <strong style="color:#fde047;">HUMAN_REVIEW</strong> → Slack alert to
            underwriting team with full risk brief attached.
          </div>
        </div>
      </div>

      <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.25);
                  border-radius:10px;padding:16px;display:flex;gap:14px;align-items:flex-start;">
        <div style="background:rgba(34,197,94,0.2);border-radius:50%;width:32px;height:32px;
                    display:flex;align-items:center;justify-content:center;flex-shrink:0;
                    color:#86efac;font-weight:700;font-size:14px;">7</div>
        <div>
          <div style="color:#86efac;font-weight:600;margin-bottom:4px;">Notifications & CRM Update</div>
          <div style="color:#94a3b8;font-size:13px;line-height:1.6;">
            Final nodes send the decision via email (Gmail/SendGrid node), update the loan
            application record in the CRM (Salesforce/HubSpot), log to Google Sheets for
            compliance, and post a summary to Slack for team visibility.
          </div>
        </div>
      </div>

    </div>
  </div>

  <!-- Decision Rules -->
  <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.25);
              border-radius:12px;padding:20px;margin-bottom:24px;">
    <div style="color:#bfdbfe;font-size:16px;font-weight:700;margin-bottom:14px;">
      📊 Automated Decision Rules
    </div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;">
      <div style="background:rgba(34,197,94,0.1);border:1px solid rgba(34,197,94,0.3);
                  border-radius:8px;padding:14px;">
        <div style="color:#86efac;font-weight:700;margin-bottom:8px;">✅ AUTO-APPROVE</div>
        <ul style="color:#e2e8f0;font-size:12px;padding-left:16px;margin:0;line-height:1.8;">
          <li>Credit score ≥ 680</li>
          <li>DTI ≤ 36%</li>
          <li>Stable employment ≥ 1 year</li>
          <li>Loan-to-income ≤ 4×</li>
        </ul>
      </div>
      <div style="background:rgba(239,68,68,0.1);border:1px solid rgba(239,68,68,0.3);
                  border-radius:8px;padding:14px;">
        <div style="color:#fca5a5;font-weight:700;margin-bottom:8px;">❌ AUTO-DENY</div>
        <ul style="color:#e2e8f0;font-size:12px;padding-left:16px;margin:0;line-height:1.8;">
          <li>Credit score &lt; 580</li>
          <li>DTI &gt; 55%</li>
          <li>Credit &lt; 620 AND DTI &gt; 45%</li>
        </ul>
      </div>
      <div style="background:rgba(234,179,8,0.1);border:1px solid rgba(234,179,8,0.3);
                  border-radius:8px;padding:14px;">
        <div style="color:#fde047;font-weight:700;margin-bottom:8px;">👤 HUMAN REVIEW</div>
        <ul style="color:#e2e8f0;font-size:12px;padding-left:16px;margin:0;line-height:1.8;">
          <li>All other cases</li>
          <li>Borderline DTI (36%–55%)</li>
          <li>Self-employed income</li>
          <li>Complex loan types</li>
        </ul>
      </div>
    </div>
  </div>

  <!-- n8n Nodes Used -->
  <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.25);
              border-radius:12px;padding:20px;">
    <div style="color:#bfdbfe;font-size:16px;font-weight:700;margin-bottom:12px;">
      🔧 n8n Nodes Used
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:8px;">
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">Webhook</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">HTTP Request</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">Code (JS)</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">OpenAI</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">Switch / IF</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">Gmail</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">Slack</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">Google Sheets</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">HubSpot / Salesforce</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">Set</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">Merge</span>
      <span style="background:rgba(99,102,241,0.2);color:#c7d2fe;border-radius:20px;
                   padding:4px 12px;font-size:12px;border:1px solid rgba(99,102,241,0.3);">Respond to Webhook</span>
    </div>
  </div>

</div>
"""


# ---------------------------------------------------------------------------
# Build the Gradio UI
# ---------------------------------------------------------------------------

def build_ui():
    demo_html_content = build_demo_html()

    with gr.Blocks(
        theme=gr.themes.Soft(primary_hue="green", secondary_hue="blue"),
        title="🏦 Loan Application Pre-Screening Agent",
    ) as demo:

        gr.HTML("""
        <div style="text-align:center;padding:28px 20px 16px;
                    background:rgba(15,23,42,0.7);border-radius:14px;margin-bottom:20px;
                    border:1px solid rgba(99,102,241,0.3);">
          <div style="font-size:42px;margin-bottom:8px;">🏦</div>
          <h1 style="color:#e2e8f0;font-size:28px;font-weight:800;margin:0 0 8px;">
            Loan Application Pre-Screening Agent
          </h1>
          <p style="color:#94a3b8;font-size:15px;max-width:640px;margin:0 auto;line-height:1.6;">
            AI-powered underwriting automation built on <strong style="color:#bfdbfe;">n8n</strong>.
            Credit scoring · DTI analysis · Employment verification · Instant decisions.
          </p>
          <div style="display:flex;justify-content:center;gap:10px;margin-top:14px;flex-wrap:wrap;">
            <span style="background:rgba(34,197,94,0.15);color:#86efac;border:1px solid rgba(34,197,94,0.35);
                         border-radius:20px;padding:4px 14px;font-size:12px;font-weight:600;">
              ✅ Auto-Approve
            </span>
            <span style="background:rgba(239,68,68,0.15);color:#fca5a5;border:1px solid rgba(239,68,68,0.35);
                         border-radius:20px;padding:4px 14px;font-size:12px;font-weight:600;">
              ❌ Auto-Deny
            </span>
            <span style="background:rgba(234,179,8,0.15);color:#fde047;border:1px solid rgba(234,179,8,0.35);
                         border-radius:20px;padding:4px 14px;font-size:12px;font-weight:600;">
              👤 Human Review
            </span>
            <span style="background:rgba(168,85,247,0.15);color:#d8b4fe;border:1px solid rgba(168,85,247,0.35);
                         border-radius:20px;padding:4px 14px;font-size:12px;font-weight:600;">
              🤖 GPT-4o-mini
            </span>
          </div>
        </div>
        """)

        with gr.Tabs():

            # ------------------------------------------------------------------
            # TAB 1 — Live Demo
            # ------------------------------------------------------------------
            with gr.Tab("🏦 Live Demo"):
                gr.HTML(demo_html_content)

            # ------------------------------------------------------------------
            # TAB 2 — Screen Application
            # ------------------------------------------------------------------
            with gr.Tab("📋 Screen Application"):
                gr.HTML("""
                <div style="background:rgba(15,23,42,0.6);border:1px solid rgba(99,102,241,0.3);
                            border-radius:10px;padding:16px;margin-bottom:16px;">
                  <div style="color:#bfdbfe;font-weight:600;margin-bottom:6px;">
                    🔑 Live AI Underwriting — Powered by GPT-4o-mini
                  </div>
                  <div style="color:#94a3b8;font-size:13px;line-height:1.6;">
                    Enter your OpenAI API key below and fill in the applicant details.
                    The AI will perform a full underwriting analysis and return a decision
                    with risk scorecard and rationale.
                  </div>
                </div>
                """)

                with gr.Row():
                    with gr.Column(scale=1):
                        api_key_input = gr.Textbox(
                            label="OpenAI API Key",
                            placeholder="sk-...",
                            type="password",
                            info="Your key is never stored. Used only for this request.",
                        )
                        applicant_name = gr.Textbox(
                            label="Applicant Name",
                            placeholder="e.g. John Smith",
                        )
                        loan_amount = gr.Number(
                            label="Loan Amount ($)",
                            minimum=1000,
                            maximum=10000000,
                            value=150000,
                            info="Total loan amount requested",
                        )
                        annual_income = gr.Number(
                            label="Annual Income ($)",
                            minimum=0,
                            maximum=10000000,
                            value=75000,
                        )
                        credit_score = gr.Slider(
                            label="Credit Score",
                            minimum=300,
                            maximum=850,
                            step=1,
                            value=700,
                            info="FICO score (300–850)",
                        )
                        monthly_debt = gr.Number(
                            label="Monthly Debt Payments ($)",
                            minimum=0,
                            value=500,
                            info="All existing monthly debt obligations (excluding new loan)",
                        )
                        employment_type = gr.Dropdown(
                            label="Employment Type",
                            choices=["Full-time", "Part-time", "Self-employed", "Gig", "Retired"],
                            value="Full-time",
                        )
                        years_employed = gr.Number(
                            label="Years at Current Employment",
                            minimum=0,
                            maximum=50,
                            value=3,
                            info="Years at current employer or in current business",
                        )
                        loan_purpose = gr.Dropdown(
                            label="Loan Purpose",
                            choices=["Mortgage", "Auto", "Personal", "Business", "Student"],
                            value="Mortgage",
                        )

                        submit_btn = gr.Button(
                            "🔍 Screen Application",
                            variant="primary",
                            size="lg",
                        )

                    with gr.Column(scale=1):
                        output_card = gr.HTML(
                            value="""
                            <div style="background:rgba(15,23,42,0.5);border:1px solid rgba(99,102,241,0.2);
                                        border-radius:12px;padding:40px;text-align:center;min-height:200px;
                                        display:flex;align-items:center;justify-content:center;">
                              <div>
                                <div style="font-size:40px;margin-bottom:12px;">📋</div>
                                <div style="color:#94a3b8;font-size:15px;">
                                  Fill in the application form and click<br>
                                  <strong style="color:#bfdbfe;">Screen Application</strong> to get
                                  an AI underwriting decision.
                                </div>
                              </div>
                            </div>
                            """,
                            label="Underwriting Decision",
                        )

                submit_btn.click(
                    fn=screen_application,
                    inputs=[
                        applicant_name,
                        loan_amount,
                        annual_income,
                        credit_score,
                        monthly_debt,
                        employment_type,
                        years_employed,
                        loan_purpose,
                        api_key_input,
                    ],
                    outputs=output_card,
                )

            # ------------------------------------------------------------------
            # TAB 3 — How It Works
            # ------------------------------------------------------------------
            with gr.Tab("⚙️ How It Works"):
                gr.HTML(HOW_IT_WORKS_HTML)

        gr.HTML("""
        <div style="text-align:center;padding:16px;margin-top:10px;">
          <div style="color:#475569;font-size:12px;">
            Built with <span style="color:#bfdbfe;">n8n</span> ·
            <span style="color:#bfdbfe;">GPT-4o-mini</span> ·
            <span style="color:#bfdbfe;">Gradio 5.9.1</span> ·
            For demonstration purposes only — not financial advice.
          </div>
        </div>
        """)

    return demo


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app = build_ui()
    app.launch()
