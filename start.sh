#!/bin/sh
set -e

uvicorn backend.main:app --host 0.0.0.0 --port 8000 &
streamlit run frontend/app.py --server.address 0.0.0.0 --server.port "${PORT:-8501}"

