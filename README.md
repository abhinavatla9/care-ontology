# care-ontology

A care-coordination **ontology + AI agent** over synthetic healthcare data. It turns raw clinical tables into typed objects, links and actions, so a coordinator can ask *"which diabetic patients are overdue for follow-up?"* and turn the answer into human-approved tasks.

> **Synthetic data only.** Built on [Synthea](https://synthea.mitre.org) (public domain). No real patient data. Not medical software.

---

## The problem

Care coordinators at a (fictional) 12-clinic network spend about 2 hours building call lists of chronic-care patients overdue for follow-up, by hand, from spreadsheets. The goal is to cut that to under 10 minutes, with every action approved by a human and logged.

Full engagement write-up: [`docs/discovery.md`](docs/discovery.md)

## The approach

An ontology in the Palantir sense:

| Concept | In this project |
|---|---|
| **Object types** | Patient, Encounter, Condition, Medication, Provider, Organization |
| **Link types** | e.g. Encounter → Patient, Provider → Organization (many → one) |
| **Actions** | Flag a care gap, create a task, assign a provider |
| **Functions** | e.g. find patients overdue for a chronic-condition follow-up |

An AI agent sits on top. It answers questions through the functions and **proposes** actions; a human approves them.

Data model, IDs, value sets and every modeling decision: [`docs/data-model.md`](docs/data-model.md)

## Principles

- **Operational, never clinical.** The agent never diagnoses or recommends treatment, and refuses clinical questions.
- **Human in the loop.** No action runs without approval.
- **Audit everything.** Every action is logged, with object IDs only and never names.
- **Data minimization.** Only fields a coordinator needs are kept.
- **Fairness by design.** No protected attributes (race, ethnicity, gender) and no financial data in any rule.

## Status

| Stage | Status |
|---|---|
| 0. Discovery + repo setup | ✅ Done |
| 1. Data exploration + data model (DuckDB) | ✅ Data model done · Pydantic models next |
| 2. Ontology functions + tests | ⏳ Planned |
| 3. Hand-written tool-calling agent | ⏳ Planned |
| 4. LangChain + LangGraph rebuild | ⏳ Planned |
| 5. Actions with human approval + audit log | ⏳ Planned |
| 6. Evals, API, Docker, CI, tracing, demo | ⏳ Planned |

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

```bash
uv sync                                   # install dependencies
uv run python scripts/fetch_data.py       # download the Synthea 1k sample into data/raw/
uv run python experiments/step1_explore.py
```

Run commands from the repo root. `data/raw/` is gitignored.

## Layout

```
docs/          discovery.md, data-model.md
scripts/       fetch_data.py: downloads the Synthea sample
experiments/   step1_explore.py: DuckDB exploration queries
src/care_ontology/   the package (in progress)
```

## License

MIT. Synthea data is public domain.