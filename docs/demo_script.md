

\# Prewise – 3–5 Minute Demo Script



\## 1. Introduction (30 seconds)



Hello everyone. Today, I'm presenting Prewise, an Agentic AI Lead Automation System designed for small technology services companies.



The main objective is to automate lead qualification, scoring, and routing using AI.



\## 2. Problem Statement (30 seconds)



Businesses receive enquiries from different channels, such as websites and Instagram.



Manually reviewing each enquiry takes time. Important leads may be missed, and sales teams may struggle to prioritise enquiries.



Prewise aims to simplify this process through automated information extraction and qualification.



\## 3. System Architecture (40 seconds)



The application is built using Python, FastAPI, Google Gemini, SQLAlchemy, and SQLite.



The workflow starts with an incoming enquiry. Gemini extracts relevant information, the scoring engine evaluates the lead, and the routing engine recommends the next action.



Lead information and activity history are stored in the database.



\## 4. Live Demonstration (90 seconds)



I will demonstrate the lead submission API using Swagger.



First, I submit a website enquiry containing a company name, service requirement, budget, and project timeline.



The system extracts the information using Gemini.



Next, the scoring engine calculates the lead score and classifies it as Hot, Warm, or Cold.



For this example, the lead receives a score of 81 and is classified as Hot.



The routing engine recommends booking a consultation.



The lead is then stored in SQLite.



I will also demonstrate duplicate prevention by submitting the same request again with the same idempotency key. The system returns the existing lead instead of creating another record.



Finally, I will show the follow-up limit and opt-out safeguards.



\## 5. Evaluation (40 seconds)



The project was evaluated using 30 synthetic leads.



Two extraction prompt versions were compared. Both achieved 93.33% classification accuracy and 93.33% routing accuracy.



Prompt V2 produced a higher average extraction confidence and was selected.



A subsequent scoring evaluation achieved 100% classification accuracy on its 30-lead synthetic test set.



The existing automated test suite also passed 48 tests.



\## 6. Conclusion (30 seconds)



Prewise demonstrates how AI-based information extraction, lead scoring, and workflow automation can support business lead management.



The current implementation includes duplicate prevention, status-transition validation, follow-up limits, and opt-out protection.



Future improvements include live channel integrations, external messaging, and consultation booking.



Thank you.



