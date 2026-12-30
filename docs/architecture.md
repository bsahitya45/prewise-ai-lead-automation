

\# Prewise – System Architecture



\## Architecture Overview



The Prewise Agentic AI Lead Automation System processes incoming enquiries through an AI-powered qualification and routing pipeline.



\## Workflow Diagram



```mermaid

flowchart TD

&#x20;   A\[Incoming Enquiry] --> B\[FastAPI Lead API]

&#x20;   B --> C\[Idempotency Check]

&#x20;   C -->|Duplicate| D\[Return Existing Lead]

&#x20;   C -->|New Lead| E\[Create Lead in SQLite]

&#x20;   E --> F\[Gemini Information Extractor]

&#x20;   F --> G\[Structured Pydantic Validation]

&#x20;   G --> H\[Lead Scoring Engine]

&#x20;   H --> I\[Hot / Warm / Cold Classification]

&#x20;   I --> J\[Lead Routing Engine]



&#x20;   J --> K\[Book Consultation Recommendation]

&#x20;   J --> L\[Follow-up Recommendation]

&#x20;   J --> M\[Nurture Recommendation]

&#x20;   J --> N\[Clarification / Human Review]



&#x20;   K --> O\[Activity Logging]

&#x20;   L --> O

&#x20;   M --> O

&#x20;   N --> O



&#x20;   O --> P\[SQLite Database]

```



\## Main Components



\### 1. API Layer

FastAPI receives lead enquiries and provides endpoints for lead submission, retrieval, activity history, follow-up recording, and status changes.



\### 2. Extraction Agent

Google Gemini extracts structured lead information, including service requirements, budget, timeline, company, and contact details.



\### 3. Scoring Engine

The scoring engine evaluates qualification signals and calculates a score from 0 to 100.



\### 4. Routing Engine

The routing engine recommends the next action based on lead temperature, confidence, clarification requirements, and human-review flags.



\### 5. Database Layer

SQLite and SQLAlchemy persist lead information, scores, statuses, follow-up counts, and activity records.



\### 6. Reliability and Safety

The system includes duplicate prevention, retry handling, status-transition validation, follow-up limits, and opt-out safeguards.



\## Data Flow



1\. An enquiry is submitted through the API.

2\. The system checks for an existing idempotency key.

3\. A new lead is stored in the database.

4\. Gemini extracts relevant information.

5\. Pydantic validates the extraction structure.

6\. The scoring engine calculates the lead score.

7\. The routing engine recommends the next action.

8\. The database stores the result and activity history.



