# semplice-notepad

A minimal FastAPI notepad app (single-file) — created while learning Docker.

![Docker Image Size](https://img.shields.io/badge/docker-image-blue) ![Python](https://img.shields.io/badge/python-3.x-blue)

## Overview

`semplice-notepad` is a very small web-notepad built with FastAPI. It's intentionally tiny — the goal of this project was to learn containerizing Python apps with Docker, so the repository emphasizes the `Dockerfile` and container workflow.

## Files

- `plain_notes.py` — the FastAPI app.
- `requirements.txt` — Python dependencies (`fastapi`, `uvicorn`, `python-multipart`, `pillow`).
- `Dockerfile` — how the app is packaged into a container (see below).

## Why emphasize the Dockerfile?

This project is intentionally minimal so I could concentrate on Docker fundamentals:
- creating reproducible images,
- multi-stage builds (size optimization),
- running the app as a non-root user,
- and basic container security / smaller final image.

If you’re reviewing the project, please check `Dockerfile` first — I welcome feedback.

## Build & run

### Run locally (no Docker)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn plain_notes:app --reload --host 0.0.0.0 --port 8000
# then open http://localhost:8000
