

\# Prewise – Evaluation Report



\## 1. Objective



The evaluation assesses the lead qualification system's ability to extract lead information, classify leads, and recommend appropriate routing actions.



\## 2. Evaluation Dataset



\- Dataset type: Synthetic lead enquiries.

\- Number of leads: 30.

\- Sources represented: Website and Instagram.

\- Evaluation categories: Hot, Warm, and Cold.



\## 3. Prompt Comparison



Two extraction prompt versions were evaluated using the same Gemini model and the same 30-lead dataset.



| Metric | Prompt V1 | Prompt V2 |

|---|---:|---:|

| Total leads | 30 | 30 |

| Successful | 30 | 30 |

| Failed | 0 | 0 |

| Classification accuracy | 93.33% | 93.33% |

| Routing accuracy | 93.33% | 93.33% |

| Average extraction confidence | 0.472 | 0.510 |



\### Interpretation



Both prompt versions achieved identical classification and routing accuracy.



Prompt V2 produced a higher average extraction confidence (0.510 compared with 0.472). Therefore, V2 was selected for the application.



Higher confidence alone does not establish better extraction correctness.



\## 4. Scoring Evaluation



A subsequent evaluation using the updated scoring implementation produced the following results:



| Metric | Result |

|---|---:|

| Total synthetic leads | 30 |

| Successful | 30 |

| Failed | 0 |

| Classification accuracy | 100% |

| Routing accuracy | 100% |



\### Per-class results



| Class | Precision | Recall | F1-score | Support |

|---|---:|---:|---:|---:|

| Hot | 1.00 | 1.00 | 1.00 | 8 |

| Warm | 1.00 | 1.00 | 1.00 | 12 |

| Cold | 1.00 | 1.00 | 1.00 | 10 |



\### Confusion Matrix



| Actual / Predicted | Hot | Warm | Cold |

|---|---:|---:|---:|

| Hot | 8 | 0 | 0 |

| Warm | 0 | 12 | 0 |

| Cold | 0 | 0 | 10 |



The updated scoring implementation correctly classified all 30 leads in this evaluation.



These results apply only to the tested synthetic dataset and should not be interpreted as guaranteed real-world performance.



\## 5. Reliability Testing



The following behaviours were tested:



\- Duplicate lead submission returned the existing lead.

\- Lead information was successfully retrieved from SQLite.

\- Activity records were stored and retrieved.

\- Three follow-ups were allowed.

\- A fourth follow-up was rejected.

\- Opted-out leads were prevented from receiving follow-ups.

\- Invalid status transitions were rejected.



The existing automated test suite also completed successfully with 48 passing tests.



\## 6. Failure Analysis and Limitations



The prompt comparison showed identical classification and routing accuracy for V1 and V2. The higher confidence of V2 did not improve these measured accuracy metrics.



The synthetic evaluation dataset is relatively small. The perfect subsequent scoring result may reflect the limited dataset and the use of scoring rules aligned with its examples.



Further evaluation is required on unseen enquiries to identify errors involving ambiguous budgets, incomplete contact details, unclear decision-maker authority, and missing project timelines.



The current implementation records follow-up activity but does not send external messages or perform actual consultation bookings.



\## 7. Conclusion



The evaluation demonstrates that the Prewise lead qualification workflow can extract structured enquiry information, classify synthetic leads, and recommend routing actions.



Prompt V2 was selected based on its higher average extraction confidence while maintaining the same measured classification and routing accuracy as V1.



Further testing on unseen and real-world data is necessary before production deployment.



