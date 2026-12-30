# Prewise – Agentic AI Lead Automation System

An AI-powered lead qualification, scoring, and routing system built for a small technology services company. The system processes incoming enquiries, extracts business requirements using Google Gemini, evaluates lead quality, and recommends the appropriate next action.

**GitHub Repository:** https://github.com/bsahitya45/prewise-ai-lead-automation

## 1. Project Overview

Businesses receive enquiries from multiple channels, but manually reviewing, qualifying, and prioritising every lead can be time-consuming.

Prewise automates this process through an agentic AI workflow that:

- Accepts website and Instagram-style enquiries.
- Extracts important lead information using Google Gemini.
- Identifies missing information and clarification requirements.
- Scores leads based on business intent and qualification signals.
- Classifies leads as Hot, Warm, or Cold.
- Recommends appropriate routing actions.
- Stores lead information and activity history in SQLite.
- Prevents duplicate processing using idempotency keys.
- Enforces follow-up limits and opt-out safeguards.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.11 |
| AI model integration | Google Gemini |
| API framework | FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Data validation | Pydantic |
| Data analysis | Pandas |
| Evaluation | Scikit-learn |
| Testing | Pytest |
| API documentation | Swagger / OpenAPI |

## 3. System Architecture

The application follows a modular workflow:

1. **Lead ingestion:** Accepts an enquiry with its source and contact information.
2. **Information extraction:** Gemini extracts the lead's name, email, company, service requirement, budget, timeline, and decision-maker information.
3. **Qualification:** Identifies missing critical information and clarification requirements.
4. **Lead scoring:** Calculates a score from 0–100 using qualification signals.
5. **Classification:** Assigns Hot, Warm, or Cold categories.
6. **Routing:** Recommends consultation booking, follow-up, nurture, clarification, or human review.
7. **Persistence:** Stores lead information, scores, statuses, and activities in SQLite.

## 4. Lead Scoring and Routing

Leads are classified using a rule-based scoring engine.

| Classification | Score |
|---|---:|
| Hot | 70–100 |
| Warm | 40–69 |
| Cold | 0–39 |

Scoring considers:

- Service requirement and scope
- Budget information
- Project timeline
- Decision-maker evidence
- Contact information
- Lead information completeness

Routing decisions include:

- Hot → Book Consultation
- Warm → Send Follow-up
- Cold → Nurture
- Missing information → Request Clarification
- Low confidence or sensitive cases → Human Review
- Opted-out lead → No Action

## 5. Project Structure

```text
Prewise-Lead-Automation/
│
├── app/
│   ├── agents/
│   │   ├── extractor.py
│   │   ├── scorer.py
│   │   ├── router.py
│   │   └── workflow.py
│   │
│   ├── api/
│   │   └── routes.py
│   │
│   ├── db/
│   │   ├── database.py
│   │   ├── models.py
│   │   └── crud.py
│   │
│   ├── models/
│   │   └── lead.py
│   │
│   └── main.py
│
├── data/
├── docs/
├── evaluation/
├── prompts/
├── scripts/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 6. Installation and Setup

### Prerequisites

- Python 3.11
- Google Gemini API key
- Git

### Clone the repository

```bash
git clone https://github.com/bsahitya45/prewise-ai-lead-automation.git
cd prewise-ai-lead-automation
```

### Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r requirements.txt
```

### Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the required Gemini API key and model settings.

Never commit your actual `.env` file or API key to GitHub.

### Run the application

```powershell
uvicorn app.main:app --reload
```

The application will be available at:

- API: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

## 7. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/leads` | Submit and process a lead |
| GET | `/api/leads/{lead_id}` | Retrieve lead details |
| GET | `/api/leads/{lead_id}/activities` | Retrieve activity history |
| POST | `/api/leads/{lead_id}/follow-up` | Record an eligible follow-up |
| POST | `/api/leads/{lead_id}/status` | Change lead status using transition rules |

## 8. Reliability and Safety

The implementation includes:

- Idempotency-key-based duplicate prevention.
- Retry handling for supported Gemini request failures.
- Structured extraction using Pydantic validation.
- Controlled lead status transitions.
- Maximum of three recorded follow-ups.
- Opt-out protection.
- Activity logging for lead processing and routing decisions.
- Separation of API, agent, database, and validation components.

### Integration Limitations

The follow-up endpoint currently records follow-up activity in the database; it does not send actual external emails or Instagram messages.

Similarly, Hot leads are routed towards consultation booking, but actual Teams or Google Meet scheduling is not integrated.

The current idempotency implementation prevents repeated webhook submissions using the same idempotency key. Cross-channel identity matching using contact details has not been fully implemented or verified.

## 9. Evaluation

The project includes synthetic lead evaluation and prompt comparison.

### Prompt Comparison

| Metric | Prompt V1 | Prompt V2 |
|---|---:|---:|
| Total leads | 30 | 30 |
| Successful | 30 | 30 |
| Failed | 0 | 0 |
| Classification accuracy | 93.33% | 93.33% |
| Routing accuracy | 93.33% | 93.33% |
| Average extraction confidence | 0.472 | 0.510 |

Prompt V2 was selected because it achieved the same classification and routing accuracy while producing a higher average extraction confidence.

A subsequent scoring evaluation achieved 100% classification and routing accuracy on 30 synthetic leads. This is a result on the tested synthetic dataset and does not establish equivalent performance on real-world enquiries.

### Run Evaluation

```powershell
python -m evaluation.run_evaluation
```

### Run Tests

```powershell
python -m pytest -v
```

Current test-suite result:

- 48 tests passed.
- 0 failures.

## 10. Limitations and Future Improvements

The current implementation is a functional prototype with the following limitations:

1. **Live channel integrations:** Website and Instagram payloads are accepted through the API, but live platform integrations are not implemented.
2. **External message delivery:** Follow-up actions are recorded in SQLite. Actual email and Instagram message delivery is not implemented.
3. **Consultation booking:** Hot leads are routed towards consultation booking, but Teams or Google Meet scheduling is not integrated.
4. **Cross-channel deduplication:** Idempotency-key-based duplicate prevention is implemented. Matching the same person across different channels using contact information has not been fully implemented or verified.
5. **Failure management:** Gemini retries are implemented, but a complete persistent error queue and end-to-end recovery for CRM write and message-delivery failures are not implemented.
6. **Evaluation coverage:** Field-level extraction accuracy, average processing latency, and API cost per lead have not been comprehensively measured.

### Future Improvements

- Integrate live website and Instagram enquiry connectors.
- Integrate external email or messaging providers.
- Connect a Teams or Google Meet booking service.
- Implement cross-channel identity matching.
- Add persistent error queues and expanded failure recovery.
- Measure extraction accuracy, latency, and cost per lead.
- Evaluate performance on larger, unseen datasets.

## 11. Security Considerations

- Store API credentials in environment variables.
- Exclude `.env`, database files, and virtual environments from version control.
- Treat incoming enquiry content as untrusted input.
- Validate structured model outputs before processing.
- Prevent follow-ups to opted-out leads.
- Use synthetic data for demonstration and evaluation.

## 12. AI Coding Assistant Disclosure

AI coding assistants were used during development to support code structuring, debugging, documentation preparation, and test-case development.

The implementation, testing, and design decisions were reviewed and refined during development. The project is presented with the intention that its functionality, assumptions, and limitations can be explained during the technical walkthrough.

## 13. Author and Project Purpose

**Project:** Prewise – Agentic AI Lead Automation

**GitHub:** https://github.com/bsahitya45/prewise-ai-lead-automation

**Purpose:** To demonstrate how AI-driven information extraction, lead qualification, scoring, and workflow automation can support business lead management.

**Status:** Core backend workflow and API implementation completed; external channel, messaging, and consultation booking integrations remain future improvements.