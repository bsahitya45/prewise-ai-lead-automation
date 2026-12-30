# Prewise – Agentic AI Lead Automation System

An AI-powered lead qualification and automation system designed to help small technology service companies process customer enquiries, identify potential business opportunities, and recommend appropriate follow-up actions.

## Project Overview

Small technology service companies receive customer enquiries through different channels, such as websites and Instagram. Manually reviewing these enquiries, identifying customer requirements, evaluating business potential, and deciding the next action can be time-consuming.

**Prewise** addresses this challenge through an AI-assisted lead automation pipeline. It uses Google Gemini to extract relevant information from natural-language enquiries, evaluates leads using a structured scoring mechanism, and determines the appropriate routing action.
## Project Objective

The objective of Prewise is to develop an AI-assisted lead automation system that streamlines customer enquiry processing for small technology service companies. It aims to extract relevant customer information, evaluate potential business opportunities, classify leads based on their priority, and recommend appropriate next actions while maintaining reliability, data validation, and human oversight.
## Key Features

- **Lead Ingestion:** Accepts simulated website and Instagram enquiries through REST APIs.
- **AI Information Extraction:** Uses Google Gemini to extract service requirements, budget, timeline, decision-maker information, contact details, and other relevant fields.
- **Structured Validation:** Uses Pydantic schemas to validate AI-generated extraction results.
- **Lead Scoring:** Evaluates leads using six factors and assigns a score out of 100.
- **Lead Classification:** Categorises leads as Hot, Warm, or Cold.
- **Intelligent Routing:** Recommends consultation booking, personalised follow-up, nurturing, clarification, or human review.
- **Database Persistence:** Stores lead information and activity history using SQLite and SQLAlchemy.
- **Duplicate Prevention:** Uses idempotency keys to prevent duplicate lead creation.
- **Follow-up Restrictions:** Enforces a maximum of three recorded follow-ups and blocks follow-ups for opted-out or closed leads.
- **Human Oversight:** Flags suspicious, contradictory, or uncertain enquiries for human review.
- **Status Management:** Supports controlled lead status transitions.
- **Automated Testing:** Includes Pytest test cases for application functionality and reliability.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| AI Model | Google Gemini |
| Data Validation | Pydantic |
| Database | SQLite |
| ORM | SQLAlchemy |
| Evaluation | Pandas, Scikit-learn |
| Testing | Pytest |
| API Documentation | Swagger UI |

## System Architecture

The application follows a modular pipeline:

1. **Lead Ingestion:** Receives customer enquiries through the FastAPI endpoint.
2. **Information Extraction:** Gemini extracts relevant customer and business information.
3. **Validation:** Pydantic validates the structured extraction output.
4. **Lead Scoring:** The scoring component evaluates the enquiry.
5. **Classification:** Assigns Hot, Warm, or Cold based on the score.
6. **Routing:** Determines the recommended next action.
7. **Persistence:** Stores lead information, scores, status, and activities in SQLite.
8. **Human Review:** Suspicious or uncertain cases are flagged for manual intervention.

### Lead Scoring Criteria

The scoring system evaluates six factors:

| Factor | Maximum Points |
|---|---:|
| Service requirement | 25 |
| Budget | 15 |
| Timeline | 20 |
| Decision-maker status | 15 |
| Contact information | 10 |
| Information completeness | 15 |
| **Total** | **100** |

### Lead Classification

| Lead Category | Score |
|---|---:|
| Hot | 70–100 |
| Warm | 40–69 |
| Cold | Below 40 |

## Project Structure

```text
Prewise-Lead-Automation/
│
├── app/
│   ├── agents/
│   │   ├── extractor.py
│   │   ├── scorer.py
│   │   ├── router.py
│   │   └── workflow.py
│   ├── api/
│   ├── core/
│   ├── db/
│   ├── models/
│   └── main.py
│
├── data/
├── evaluation/
├── prompts/
├── tests/
├── docs/
├── .env.example
├── .gitignore
└── requirements.txt
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/bsahitya45/prewise-ai-lead-automation.git
cd prewise-ai-lead-automation
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

```env
GEMINI_API_KEY=your_api_key_here
EXTRACTION_PROMPT_VERSION=v2
```

Add your own Gemini API key locally. Never commit `.env` or expose API credentials.

### 5. Start the application

```bash
uvicorn app.main:app --reload
```

Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/leads` | Submit and process a lead |
| GET | `/api/leads/{lead_id}` | Retrieve lead details |
| GET | `/api/leads/{lead_id}/activities` | Retrieve activity history |
| POST | `/api/leads/{lead_id}/follow-up` | Record a follow-up |
| POST | `/api/leads/{lead_id}/status` | Update lead status |

## Evaluation Results

The project includes two separate evaluation exercises. Their results are reported independently.

### 1. Lead Classification and Routing Evaluation

The uploaded evaluation results contain 30 synthetic leads.

| Metric | Result |
|---|---:|
| Total leads | 30 |
| Successful | 30 |
| Failed | 0 |
| Classification accuracy | 100% |
| Routing accuracy | 100% |

All 30 expected lead classifications matched the predicted classifications, and all 30 expected routing actions matched the predicted actions in this evaluation file.

### 2. Extraction Prompt Comparison

Two extraction prompt versions were evaluated using 30 synthetic leads each.

| Metric | Prompt V1 | Prompt V2 |
|---|---:|---:|
| Total leads | 30 | 30 |
| Successful | 30 | 30 |
| Failed | 0 | 0 |
| Classification accuracy | 93.33% | 93.33% |
| Routing accuracy | 93.33% | 93.33% |
| Average extraction confidence | 0.472 | 0.510 |

**Selected Version: Prompt V2**

Prompt V2 was selected because it maintained the same classification and routing accuracy while achieving higher average extraction confidence.

These results represent separate evaluation runs and should not be interpreted as one combined metric.

## Reliability and Safety

The system incorporates several safeguards:

- Idempotency-based duplicate prevention.
- Controlled lead status transitions.
- Maximum of three recorded follow-ups.
- Opt-out and closed-lead follow-up restrictions.
- Structured AI output validation.
- Retry handling for extraction failures.
- Detection of possible prompt-injection attempts.
- Human review for suspicious or uncertain enquiries.
- Synthetic customer data for evaluation and demonstration.

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The project test suite previously completed with **48 passing tests**.

## Current Limitations

- Website and Instagram are represented through simulated API inputs; live platform integrations are not implemented.
- Consultation booking is recommended as a routing action; an actual calendar booking is not performed.
- Follow-up endpoints record follow-up activity but do not send real emails or Instagram messages.
- Cross-channel identity matching is not implemented.
- A complete external CRM integration and persistent delivery error queue are not implemented.

## Repository

GitHub: https://github.com/bsahitya45/prewise-ai-lead-automation

## Conclusion

Prewise demonstrates how AI-powered information extraction, structured lead scoring, and intelligent routing can streamline the lead qualification process. By combining automation with validation, reliability safeguards, and human oversight, the system provides a structured approach to managing customer enquiries and prioritising potential business opportunities.
