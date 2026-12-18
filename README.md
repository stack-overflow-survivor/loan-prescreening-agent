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

# Loan Prescreening Agent

Screens loan applications with credit checks and risk scoring and routes borderline cases to underwriters.

**Status:** Working prototype | **Stack:** Python, Gradio, OpenAI | **Run:** `python app.py`

[What It Does](#what-it-does) · [Decision Logic](#decision-logic) · [Project Structure](#project-structure)

## What It Does

* **Application intake**: Collects applicant, income, debt, credit, and employment inputs in a Gradio interface.
* **Risk checks**: Calculates debt to income and loan to income ratios from the submitted values.
* **Decision routing**: Separates clear cases from borderline cases that need a human underwriter.
* **Workflow link**: The original README linked an n8n workflow for webhook intake and notifications.

## Decision Logic

The thresholds below come from the original README and describe the intended routing rules.

```text
Approve when credit is at least 680 and debt to income is at most 36 percent
Deny when credit is below 580 or debt to income is above 55 percent
Review all other cases with a human underwriter
```

## Project Structure

```text
loan-prescreening-agent/
  app.py
  requirements.txt
  README.md
```

## Setup Notes

Install the packages in `requirements.txt`, set the OpenAI key in the environment or Space secrets, then run `python app.py`.

Built by Aravind Kumar. More systems at github.com/stack-overflow-survivor

Part of a public AI engineering portfolio covering serving, agents, retrieval, and evaluation.
