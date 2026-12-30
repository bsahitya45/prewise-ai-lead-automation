\# Project Reflection



Building the Prewise Digital Agentic AI Lead Automation system helped me understand how AI agents can support real-world business workflows beyond simply generating text. I worked on designing a pipeline that extracts information from enquiries, qualifies leads, assigns scores, and recommends suitable next actions.



One of the most important learning experiences was integrating Gemini with structured Pydantic outputs. I also learned how to implement lead scoring, routing decisions, database persistence, status transitions, duplicate prevention through idempotency keys, and follow-up safeguards.



Testing helped me identify and fix issues in the workflow, particularly around valid status transitions and preventing follow-ups for opted-out leads. The synthetic evaluation provided useful insights into classification and routing performance. However, I recognise that results from a limited synthetic dataset do not guarantee the same performance in real-world enquiries.



The project also has limitations. Live website and Instagram integrations, actual message delivery, and consultation booking integrations are not implemented. Cross-channel identity matching and broader evaluation with real-world-like data would be valuable improvements.



Overall, this assignment strengthened my understanding of building practical AI-powered automation systems by combining LLMs, backend development, databases, validation, and testing. It also taught me the importance of reliability, privacy, and human oversight when developing agentic AI applications.

