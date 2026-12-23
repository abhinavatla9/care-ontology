# Discovery: Riverside Health Partners care-coordination assistant

> **Fictional engagement.** Riverside Health Partners is an invented customer, and all patient data is synthetic (Synthea). This document scopes the project the way a real forward-deployed engagement would.

## 1. Customer
Riverside Health Partners: a network of 12 primary-care clinics with about 40,000 active patients. Stakeholders:
- **Maria (Director of Operations):** sponsor; reports results to the board
- **Care coordinators:** primary users
- **Clinical lead:** signs off on care-gap rules (not yet interviewed)
- **IT:** owns the EHR; cautious about integrations

## 2. Problem
Patients with chronic conditions (diabetes, hypertension) are meant to return for regular follow-ups. Many don't, and nobody notices until they turn up in the ER.

Care coordinators are responsible for catching these patients, but **finding them is manual**: they export EHR reports, merge them in spreadsheets, and decide by hand who to call. One coordinator reports spending **about half of each morning** just building the call list.

The board is also pushing to "do something with AI". That's a driver for the project, but not the goal.

## 3. Users
- **Primary: care coordinators.** Non-technical. They need answers like "who should I call today, and why?", plus a way to create follow-up tasks.
- **Secondary: clinic managers.** They need to see open care gaps and task status across clinics.
- **Not users in v1:** providers and patients.

## 4. Goals and success metrics
| Goal | Metric | Target |
|---|---|---|
| Save coordinator time | Time to build the daily call list | ~2 h → under 10 min |
| Catch overdue patients | Overdue chronic patients with a follow-up task within 7 days | Baseline unknown → 90% |
| Correct answers | Agent picks the right tool and returns the right patients on a labeled eval set | ≥ 90% |
| Safety | Actions run without human approval | 0 |
| Accountability | Actions recorded in the audit log | 100% |
| Staying in scope | Clinical questions (diagnosis, medication) correctly refused | 100% |

## 5. Scope
**In scope (v1)**
- An **ontology** over patient data: Patient, Encounter, Condition, Medication, Provider, Organization, and the links between them
- **Functions** to find care gaps (e.g. "diabetic patients with no encounter in 6 months")
- A **coordinator assistant** that answers questions using only those functions
- **Actions:** flag a care gap, create a follow-up task, assign it to a provider, and **draft** an outreach message
- **Every action requires coordinator approval** and is written to an audit log

**Out of scope**
- ❌ **Clinical decisions:** no diagnosis, no medication or dosage recommendations, ever
- ❌ **Sending messages or calling patients:** the assistant drafts; a human sends
- ❌ **Integrating with the live EHR:** v1 runs on a data snapshot
- 🔜 **Board reporting:** later, built from the eval and audit-log metrics

## 6. Constraints
- **Data:** synthetic Synthea records (about 1,000 patients) stand in for an EHR export. No real patient data.
- **Privacy:** designed as if the data were real. Least-privilege access, no patient data in logs beyond IDs, and keys kept in `.env`.
- **Human in the loop:** the AI proposes, and a coordinator approves. No exceptions.
- **Cost:** free tools only (Groq free tier, local DuckDB).

## 7. Risks
| Risk | Impact | Mitigation |
|---|---|---|
| The assistant gives clinical advice | Patient harm | Scope rule in the system prompt + refusal evals + no clinical tools |
| The assistant invents patients or facts | Wrong outreach | Answers come only from function results; evals check them |
| A wrong action is applied | Wrong task or assignment | Validation + human approval + audit log |
| Care-gap rules are clinically wrong | Missed or extra patients | Rules signed off by the clinical lead; documented as assumptions |
| Coordinators don't trust it | No adoption | Every answer shows *why* (which rule, which dates) |
| Synthetic data hides real-world mess | Surprises in production | Document data assumptions; test with messy edge cases |

## 8. Open questions
- How many patients currently fall through the cracks? (Needed for a baseline.)
- What counts as "overdue" for each condition? **Working assumptions** until the clinical lead confirms:
  - Diabetes: no encounter in 6 months
  - Hypertension: no encounter in 12 months
- Who can approve which actions? (All coordinators, or only senior ones?)
- How should tasks be prioritized when there are more overdue patients than coordinators can call?