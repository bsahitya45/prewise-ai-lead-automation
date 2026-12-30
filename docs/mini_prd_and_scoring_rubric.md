

\# Prewise – Mini Product Requirements Document and Scoring Rubric



\# Part A: Mini Product Requirements Document



\## 1. Product Name

Prewise – Agentic AI Lead Automation System



\## 2. Problem Statement

Small technology services companies receive enquiries through different channels. Manually reviewing and prioritising these enquiries can delay responses and result in missed business opportunities.



\## 3. Product Objective

Develop an AI-powered system that extracts lead information, evaluates lead quality, and recommends appropriate next actions.



\## 4. Target Users

\- Sales representatives

\- Business development teams

\- Small technology services companies

\- Lead management teams



\## 5. Functional Requirements



| ID | Requirement |

|---|---|

| FR1 | Accept website and Instagram enquiry data |

| FR2 | Extract lead information using Gemini |

| FR3 | Identify missing critical information |

| FR4 | Generate clarification questions |

| FR5 | Calculate lead scores from 0–100 |

| FR6 | Classify leads as Hot, Warm, or Cold |

| FR7 | Recommend appropriate routing actions |

| FR8 | Store leads and activity records in SQLite |

| FR9 | Prevent duplicate submissions using idempotency keys |

| FR10 | Enforce valid lead status transitions |

| FR11 | Enforce a maximum of three follow-up records |

| FR12 | Prevent follow-ups to opted-out leads |



\## 6. Non-Functional Requirements



\- Structured and validated AI responses.

\- Reliable database persistence.

\- Retry handling for supported AI request failures.

\- Secure API-key management.

\- Activity logging for traceability.

\- Protection against unintended follow-ups.

\- Modular and maintainable Python code.



\## 7. Technology Stack



Python, FastAPI, Google Gemini, Pydantic, SQLAlchemy, SQLite, Pandas, Scikit-learn, and Pytest.



\## 8. Scope and Limitations



The current implementation supports API-based enquiry submission, extraction, qualification, scoring, routing recommendations, and database persistence.



Direct website and Instagram integrations, external messaging delivery, and actual consultation booking remain future enhancements.



\## 9. Success Criteria



\- Successful processing of synthetic lead enquiries.

\- Correct lead classification on the evaluation dataset.

\- Appropriate routing recommendations.

\- Duplicate prevention.

\- Valid status-transition enforcement.

\- Follow-up limit enforcement.

\- Opt-out protection.



\# Part B: Lead Scoring Rubric



\## 1. Scoring Overview



Each lead receives a score between 0 and 100 based on six qualification dimensions.



| Dimension | Maximum Points |

|---|---:|

| Service requirement | 25 |

| Budget | 15 |

| Timeline | 20 |

| Decision-maker | 15 |

| Contact information | 10 |

| Information completeness | 15 |

| \*\*Total\*\* | \*\*100\*\* |



\## 2. Scoring Interpretation



\### Service Requirement – 25 Points

Evaluates whether the requested service is missing, generic, identified, or clearly scoped.



\### Budget – 15 Points

Evaluates whether budget information is missing, mentioned, quantified, or sufficiently confirmed.



\### Timeline – 20 Points

Evaluates project urgency and whether a clear implementation timeline is provided.



\### Decision-Maker – 15 Points

Evaluates whether the enquiry sender has confirmed decision-making authority.



\### Contact Information – 10 Points

Evaluates the availability of contact methods such as email and phone.



\### Information Completeness – 15 Points

Evaluates the availability of the lead's name, company, and location.



\## 3. Lead Classification



| Score | Classification |

|---|---|

| 70–100 | Hot |

| 40–69 | Warm |

| 0–39 | Cold |



\## 4. Routing Guidelines



| Lead Condition | Recommended Action |

|---|---|

| Hot | Book Consultation |

| Warm | Send Follow-up |

| Cold | Nurture |

| Missing critical information | Request Clarification |

| Low confidence or sensitive case | Human Review |

| Opted-out | No Action |



\## 5. Scoring Principles



\- Missing information should not be treated as confirmed evidence.

\- Explicit buying intent and decision-maker evidence should influence qualification.

\- Scores should be accompanied by reasons and supporting signals.

\- Low-confidence cases should be reviewed rather than treated as certain.

\- Classification and routing should follow defined business rules.



