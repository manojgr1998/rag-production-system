#!/bin/bash

# Start the FastAPI backend in the background (using the & symbol)
python -m uvicorn api:app --host 0.0.0.0 --port 8000 &

# Start the Streamlit frontend in the foreground
python -m streamlit run ui.py --server.port 8501 --server.address 0.0.0.0