# Data model

How Synthea's raw CSVs map onto the care-ontology. **Every field must earn its place:** it is kept only if the use case in [discovery.md](discovery.md) needs it (finding and contacting overdue chronic patients).

**Principles**
- **Data minimization:** expose only what coordinators need. Every extra field is more to protect and more ways for the agent to go wrong.
- **No protected attributes in v1:** race, ethnicity and gender are excluded, so the agent can't use them, even unintentionally, to prioritize patients.
- **No financial data:** prevents prioritizing patients by cost or coverage.
- **Logs record IDs only,** never names.

## Source data
Synthea 1k-patient CSV sample (synthetic, public domain), fetched by `scripts/fetch_data.py` into `data/raw/` (gitignored).

| File | Rows | Used in v1 |
|---|---|---|
| patients.csv | 1,163 | ✅ |
| encounters.csv | 61,459 | ✅ |
| conditions.csv | 38,094 | ✅ |
| medications.csv | 56,430 | ✅ (context only, never recommended) |
| providers.csv | 5,056 | ✅ |
| organizations.csv | 1,127 | ✅ |
| observations.csv | 531,144 | 🔜 later (lab results) |
| careplans.csv | 3,931 | 🔜 later |
| 10 other files (claims, payers, imaging, devices, supplies, immunizations, allergies, procedures, …) | – | ❌ outside the use case |

**Notes**
- There are 1,163 patients (not 1,000): the sample includes **deceased** patients.
- Providers (5,056) and organizations (1,127) cover a whole state, and most are never linked to our patients.

## Object types

### Patient
Source: `patients.csv` (25 columns → **5 kept**)

| Field | Source column | Type | Why it's kept |
|---|---|---|---|
| `id` | `Id` | str | Primary key; every link points to it |
| `birthdate` | `BIRTHDATE` | date | Age |
| `deathdate` | `DEATHDATE` | date \| None | Exclude deceased patients from care gaps |
| `first_name` | `FIRST` | str | The coordinator needs to know who to call |
| `last_name` | `LAST` | str | The coordinator needs to know who to call |

**Dropped**
| Columns | Why dropped |
|---|---|
| `SSN`, `DRIVERS`, `PASSPORT` | High-risk identifiers; not needed to find or contact a patient |
| `ADDRESS`, `LAT`, `LON` | Coordinators call patients; precise location isn't needed |
| `CITY`, `COUNTY`, `ZIP`, `STATE` | Not needed (STATE has a single value across the sample) |
| `HEALTHCARE_EXPENSES`, `HEALTHCARE_COVERAGE` | Financial data; risk of prioritizing patients by cost |
| `RACE`, `ETHNICITY` | Protected attributes; fairness risk |
| `GENDER` | Not needed by v1 care-gap rules. Revisit if a sex-specific rule is added (e.g. screenings) |
| `PREFIX`, `SUFFIX`, `MAIDEN`, `MARITAL`, `BIRTHPLACE` | Not needed for the use case |

### Encounter
_To be designed._

### Condition
_To be designed._

### Medication
_To be designed._

### Provider
_To be designed._

### Organization
_To be designed._

## Link types
_To be designed after inspecting the ID columns in each table._

## Data gaps
Found during the data audit. They would be raised with the customer in a real engagement.
- **No phone number:** coordinators can't actually call anyone from this data. v1 identifies *who* to contact; contact details come from the EHR.
- **No preferred contact time:** availability can't be inferred, and must not be inferred from demographics.