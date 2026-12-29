# Data Model: care-ontology v1

This document defines the **object types**, **link types** and **value sets** of the care-ontology, and records every modeling decision and why it was made.

- **Source:** Synthea synthetic patient data, 1k-patient CSV sample (public domain, https://synthea.mitre.org). No real patient data is used.
- **Explored with:** DuckDB (`experiments/step1_explore.py`).

---

## 1. Modeling principles

| Principle | What it means here |
|---|---|
| **Data minimization** | Keep only fields a care coordinator needs to find overdue patients and create follow-up tasks. |
| **No protected attributes** | Race, ethnicity and gender are excluded, so they cannot influence prioritization. |
| **No financial data** | Costs, coverage, expenses and revenue are excluded, so ability to pay cannot influence prioritization. |
| **Stable IDs** | Every object has an ID that is unique and identical on every reload. Actions and the audit log reference objects by ID. |
| **IDs in logs, never names** | Audit logs record object IDs only. |
| **Codes are identifiers** | SNOMED CT and RxNorm codes are stored as **strings**, even though DuckDB infers them as BIGINT. They are labels, not numbers. |

---

## 2. Source files

The Synthea sample has 18 CSV files.

| Status | Files |
|---|---|
| **Used in v1** | patients, encounters, conditions, medications, providers, organizations |
| **Later** | observations (e.g. lab results), careplans |
| **Out of scope: financial** | claims, claims_transactions, payers, payer_transitions |
| **Out of scope: not needed for v1** | allergies, devices, imaging_studies, immunizations, procedures, supplies |

Row counts: patients 1,163 · encounters 61,459 · conditions 38,094 · medications 56,430 · providers 5,056 · organizations 1,127

---

## 3. Object types

### 3.1 Patient
A person receiving care. Source: `patients.csv`

| Field | Type | Source column | Notes |
|---|---|---|---|
| id | str | Id | Primary key |
| birthdate | date | BIRTHDATE | |
| deathdate | date, nullable | DEATHDATE | null = alive |
| first_name | str | FIRST | |
| last_name | str | LAST | |

- **ID:** `Id` is unique (1,163 distinct = 1,163 rows) ✅
- **Dropped:**
  - SSN, DRIVERS, PASSPORT: high-risk identifiers, not needed
  - ADDRESS, CITY, COUNTY, STATE, ZIP, LAT, LON: not needed (STATE has a single value)
  - HEALTHCARE_EXPENSES, HEALTHCARE_COVERAGE: financial
  - RACE, ETHNICITY: protected attributes
  - GENDER: not needed by any v1 rule (revisit only if a sex-specific screening rule is added)
  - PREFIX, SUFFIX, MAIDEN, MARITAL, BIRTHPLACE: not needed
- **Note:** the 1,163 rows include deceased patients. Care-gap rules must only consider patients with `deathdate` null.

### 3.2 Encounter
A visit between a patient and a provider at an organization. Source: `encounters.csv`

| Field | Type | Source column | Notes |
|---|---|---|---|
| id | str | Id | Primary key |
| start | timestamp (tz) | START | When the visit happened |
| patient_id | str | PATIENT | Link → Patient |
| provider_id | str | PROVIDER | Link → Provider |
| organization_id | str | ORGANIZATION | Link → Organization |
| encounter_class | str | ENCOUNTERCLASS | e.g. wellness, ambulatory, emergency |
| code | str | CODE | SNOMED CT |
| description | str | DESCRIPTION | |
| reason_code | str, nullable | REASONCODE | SNOMED CT; filled for only 26% of rows |
| reason_description | str, nullable | REASONDESCRIPTION | |

- **ID:** `Id` is unique (61,459 distinct = 61,459 rows) ✅
- **Dropped:** STOP (only the start matters for "last visit"), PAYER, BASE_ENCOUNTER_COST, TOTAL_CLAIM_COST, PAYER_COVERAGE (financial)
- **Reason fill rate:** 15,957 / 61,459 = **26%**. The reason fields are **display-only** and are not used in any rule.

### 3.3 Condition
A diagnosis recorded for a patient. Source: `conditions.csv`

| Field | Type | Source column | Notes |
|---|---|---|---|
| id | str | derived | `"<patient>:<code>:<start>"` |
| start | date | START | Date diagnosed |
| stop | date, nullable | STOP | null = still active |
| patient_id | str | PATIENT | Link → Patient |
| encounter_id | str | ENCOUNTER | Link → Encounter (where it was diagnosed) |
| code | str | CODE | SNOMED CT |
| description | str | DESCRIPTION | |

- **ID:** the source has no Id column. The natural key **patient + code + start** is unique (38,094 distinct = 38,094 rows) ✅
- **Why a natural key, not a row number:** row numbers change if the file order changes, which would break audit-log references. The natural key is the same on every reload.

### 3.4 Medication
A medication given or prescribed. Context only: no action targets a medication. Source: `medications.csv`

| Field | Type | Source column | Notes |
|---|---|---|---|
| id | str | derived | Hash of all source columns (see below) |
| start | timestamp (tz) | START | |
| stop | timestamp (tz), nullable | STOP | null = current |
| patient_id | str | PATIENT | Link → Patient |
| encounter_id | str | ENCOUNTER | Link → Encounter |
| code | str | CODE | RxNorm |
| description | str | DESCRIPTION | |
| reason_code | str, nullable | REASONCODE | SNOMED CT |
| reason_description | str, nullable | REASONDESCRIPTION | |

- **Dropped:** PAYER, BASE_COST, PAYER_COVERAGE, TOTALCOST (financial), DISPENSES (not needed)
- **ID investigation:**
  - patient + code + start → 54,841 distinct (not unique)
  - \+ encounter → 56,065 (not unique)
  - \+ stop → still not unique
  - all columns (`DISTINCT *`) → 56,430 = total rows, so there are no exact duplicates
- **What the repeats are:** in the same visit a patient can get the same drug as a **one-off dose** (start = stop, 1 dispense) and a **12-month prescription** (12 dispenses). Some visits also have two identical one-off doses that differ only in dropped columns (dispenses, cost).
- **Decision:** the ID is a **hash of all original source columns**, computed at load. It is unique and stable. Two Medication objects can look identical after minimization; this is expected and harmless because medications are context only.

### 3.5 Provider
A clinician who can be assigned follow-up tasks. Source: `providers.csv`

| Field | Type | Source column | Notes |
|---|---|---|---|
| id | str | Id | Primary key |
| organization_id | str | ORGANIZATION | Link → Organization |
| name | str | NAME | |
| speciality | str | SPECIALITY | 63 distinct values |

- **ID:** `Id` is unique (5,056 distinct = 5,056 rows) ✅
- **Dropped:**
  - GENDER: protected attribute
  - ADDRESS, CITY, STATE, ZIP, LAT, LON: not needed (the organization gives location)
  - UTILIZATION: a **lifetime encounter count**, not current workload. Real workload is open tasks per provider, which this system creates and tracks itself.

### 3.6 Organization
A clinic or care site. Source: `organizations.csv`

| Field | Type | Source column | Notes |
|---|---|---|---|
| id | str | Id | Primary key |
| name | str | NAME | |
| phone | str | PHONE | Business number, not personal data |

- **ID:** `Id` is unique (1,127 distinct = 1,127 rows) ✅
- **Dropped:** ADDRESS, CITY, STATE, ZIP, LAT, LON (not needed), REVENUE (financial), UTILIZATION (lifetime count, as for Provider)

---

## 4. Link types

| Link | From → To | Cardinality | Via |
|---|---|---|---|
| encounter_patient | Encounter → Patient | many → one | encounters.PATIENT |
| encounter_provider | Encounter → Provider | many → one | encounters.PROVIDER |
| encounter_organization | Encounter → Organization | many → one | encounters.ORGANIZATION |
| condition_patient | Condition → Patient | many → one | conditions.PATIENT |
| condition_encounter | Condition → Encounter | many → one | conditions.ENCOUNTER |
| medication_patient | Medication → Patient | many → one | medications.PATIENT |
| medication_encounter | Medication → Encounter | many → one | medications.ENCOUNTER |
| provider_organization | Provider → Organization | many → one | providers.ORGANIZATION |

Read in reverse, each is one → many: one patient has many encounters, one organization has many providers, and so on.

```
                 Organization
                 ▲          ▲
                 │          │
             Provider       │
                 ▲          │
                 │          │
Patient ◄──── Encounter ────┘
  ▲   ▲          ▲   ▲
  │   │          │   │
  │   └─ Condition   │
  │                  │
  └──── Medication ──┘
```

---

## 5. Value sets

A value set is the list of codes that count as one condition for a rule.

| Value set | Codes (SNOMED CT) | Rows | How it was decided |
|---|---|---|---|
| **Diabetes** | 44054006 | 73 | 6 type 2 complication codes were checked (90781000119102, 1551000119108, 97331000119101, 1501000119109, 422034002, 368581000119106). Every patient with a complication code also has 44054006 (`NOT IN` check returned 0), so 44054006 alone is enough. |
| **Hypertension** | 59621000 | 292 | The only hypertension code in the data. |

- **Excluded:** 15777000 Prediabetes (341 rows). It is not diabetes and would inflate the call list.

---

## 6. Rule assumptions (to confirm with the customer)

| Assumption | Value | Source |
|---|---|---|
| Diabetes follow-up interval | 6 months | discovery.md |
| Hypertension follow-up interval | 12 months | discovery.md |
| Encounter classes that count as a follow-up | wellness, ambulatory, outpatient | Modeling assumption |
| Encounter classes that do **not** count | emergency, urgentcare, inpatient | An ER visit is not a planned chronic-care review |
| Patients considered | alive only (`deathdate` null) with an active condition (`stop` null) | Modeling assumption |

---

## 7. Data gaps and quality notes

| Gap | Impact |
|---|---|
| No patient phone number | Tasks cannot include a contact number. The coordinator looks it up in their own system. |
| No preferred contact time | Cannot schedule calls by preference. |
| Encounter reason is 26% filled | Reasons are display-only and cannot drive rules. |
| Medication has no natural key | Uses a hash ID (see 3.4). |
| Codes inferred as BIGINT | Cast to string at load. |
| Mixed date types | Condition start/stop are DATE; Encounter and Medication times are TIMESTAMP WITH TIME ZONE. Compare carefully. |
| 1,127 organizations vs 12 clinics in discovery.md | The synthetic data covers far more sites than the fictional customer. See open questions. |

---

## 8. Open questions

1. Should v1 scope the demo to 12 organizations to match the discovery scenario, or use all 1,127?
2. Should any rule ever use lab results (e.g. HbA1c in observations)? Deferred to a later version.
3. Are the follow-up intervals and encounter-class assumptions right? To validate with the customer (Maria, ops director).