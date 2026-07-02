# HireCopilot

AI hiring intelligence platform for job DNA, candidate ranking, hidden gems, and explainable shortlist review.

## Local

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
streamlit run frontend/app.py --server.port 8501
```

## Docker

```bash
docker build -t hirecopilot .
docker run -p 8501:8501 hirecopilot
```
