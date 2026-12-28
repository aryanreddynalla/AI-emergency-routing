# AI Emergency Healthcare Routing Assistant

A student prototype developed for the Smart India Hackathon 2026 internal selection, exploring how a responder could match an emergency caller with a suitable hospital.

The main web application uses **Python, FastAPI, HTML, JavaScript and Bootstrap**. Its current interpretation engine uses **keyword and contextual rules**, rather than a trained machine-learning model or LLM.

> Educational prototype only. It is not a clinical decision system or a live emergency service. Hospital availability and distances come from the local dataset, not verified live feeds.

## What this version implements

- Typed caller statements with rule-based symptom, urgency and specialty extraction.
- Location recognition for Hyderabad and Secunderabad.
- Hospital filtering by location, specialty, doctor availability, emergency availability and a stored freshness value of 15 minutes or less.
- Ranked recommendations and up to three alternatives, using stored distance and availability information.
- An explanation of the selected facility and a human confirmation step in the interface.
- A hospital dashboard that updates operational status in the local JSON file.
- A browser-only hospital notification simulation; no actual message is sent.

## Main application structure

```text
backend/
  api.py           # FastAPI application documented here
  hospitals.json   # Local hospital dataset
  main.py          # Additional Python entry point
frontend/
  index.html       # Dashboard, caller input and routing result
  hospital.html    # Additional hospital page
AI_PROJECT.py
request_passer.py
```

The instructions below run `backend/api.py` with `frontend/index.html`. The other Python entry points are not required for this workflow.

## Run locally

Use Python 3 and a virtual environment. From the repository root on macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install fastapi uvicorn pydantic
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000 --reload
```

In a second terminal, from the repository root:

```bash
python3 -m http.server 5500 --bind 127.0.0.1 --directory frontend
```

- Web interface: http://127.0.0.1:5500
- Interactive API documentation: http://127.0.0.1:8000/docs

The frontend expects the API on port **8000**. Bootstrap assets load from a CDN, so the interface needs internet access for those assets. These instructions are based on source inspection; they have not been independently runtime-tested.

## Demo walkthrough

1. Open the hospital dashboard and inspect the local dataset.
2. Open Emergency Caller & Matching and enter a fictional caller statement mentioning a supported location.
3. Inspect the extracted symptoms, urgency and specialty.
4. Review the recommendation and alternatives, or the clarification/no-match result.
5. Confirm a selection to display the simulated notification.

Updating a hospital changes `backend/hospitals.json` in your local checkout.

## API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Application status |
| GET | `/hospitals` | Read the local hospital dataset |
| POST | `/find-hospital` | Match a supplied service and location |
| POST | `/route-emergency` | Interpret a caller message and rank matching facilities |
| PUT | `/update-hospital` | Update local hospital availability and timing |

## Current limitations

- Rule matching can misinterpret language; no clinical accuracy claim is made.
- Distances are stored values, not live maps, traffic estimates or ambulance ETAs.
- Freshness is a stored number; this version does not continuously age records using timestamps.
- Notification and confirmation are prototype UI behavior, not verified hospital communication or enforced dispatch authorization.
- The main workflow does not implement live ambulance dispatch, speech recognition or automatic escalation.
- There is no authentication on the update endpoint; this setup is intended for local demonstration.
- Dependencies are not pinned and an automated test suite is not documented for this version.

## Next improvements

- Add repeatable tests for interpretation, ranking and missing-data cases.
- Replace stored freshness values with timestamps.
- Add authentication and validation before considering a hosted demo.
- Document individual team contributions and add a short demo recording.

## Project context

Student team prototype for the Smart India Hackathon internal selection. Participation in the internal event does not imply selection for the next stage.
