# LLM Monitor

A monitoring dashboard for Retrieval-Augmented Generation (RAG) applications that tracks LLM usage, API costs, response latency, and potential hallucination risks.

Built with Python and FastAPI, the project records model interactions and presents monitoring data through a dashboard.

## Overview

LLM Monitor was developed to explore the reliability and operational costs of LLM-powered applications.

It combines a RAG question-answering workflow with a monitoring backend that collects information about model calls, response timing, token usage, and potential unsupported claims.

The goal is to make LLM application behavior easier to inspect and evaluate during development.

## Features

- LLM request logging and monitoring
- API cost tracking in USD
- Input and output token usage tracking
- Retrieval, generation, and total latency measurement
- Average, P50, and P95 latency statistics
- Hallucination risk scoring and flagging
- Unsupported claim tracking
- Retrieved context logging
- RAG-based question-answering endpoint
- Monitoring dashboard with aggregated statistics
- Backend health endpoint

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI |
| Database | SQLAlchemy |
| Data Storage | SQLite or configured database |
| Frontend | HTML, CSS, JavaScript, Jinja2 |
| LLM Integration | LLM APIs |
| Retrieval | RAG |
| Deployment | Docker |

## Project Structure

```text
llm-monitor/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── monitor.py
│   │   ├── hallucination.py
│   │   └── db.py
│   ├── demo_rag/
│   │   └── rag_app.py
│   ├── static/
│   ├── templates/
│   │   └── dashboard.html
│   ├── Dockerfile
│   └── requirements.txt
├── requirements.txt
└── README.md
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serves the monitoring dashboard |
| POST | `/api/ask` | Sends a query to the RAG application |
| GET | `/api/logs` | Retrieves recorded LLM calls |
| GET | `/api/stats` | Returns aggregated monitoring statistics |
| GET | `/health` | Checks application health |

## Monitoring Metrics

The statistics API provides:

- Total number of LLM calls
- Total recorded API cost
- Average latency
- P50 and P95 latency
- Number of hallucination-flagged responses
- Hallucination flag rate
- Recent cost and latency trends

Each recorded interaction can include query details, model information, generated output, token counts, cost, latency, hallucination risk score, unsupported claims, and retrieved context.

## How It Works

1. A user submits a question through the application.
2. The backend forwards the query to the RAG application.
3. The RAG workflow retrieves relevant context and generates a response.
4. Monitoring information is recorded for the LLM interaction.
5. The backend exposes logs and aggregated statistics through API endpoints.
6. The dashboard presents monitoring information for inspection.

## Running the Project

### Prerequisites

- Python 3.10+
- pip
- Required API credentials for the configured LLM provider

### Installation

Clone the repository:

```bash
git clone https://github.com/Sreejarayal7/llm-monitor.git
cd llm-monitor
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables in a `.env` file based on the variables used by the application.

### Start the Backend

From the project directory, run the command appropriate for your package structure:

```bash
uvicorn backend.app.main:app --reload
```

If running from inside the backend directory:

```bash
uvicorn app.main:app --reload
```

Open the dashboard at:

```text
http://127.0.0.1:8000/
```

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

## Project Goals

This project explores practical monitoring approaches for LLM applications, with emphasis on cost awareness, performance measurement, and identifying potential hallucination risks.

## Limitations

- Hallucination scores are indicators and should not be treated as proof that a response is correct or incorrect.
- Monitoring results depend on the quality of the underlying detection and evaluation logic.
- API costs depend on the provider, model, and usage configuration.

## Author

Sreeja Rayal

[GitHub Profile](https://github.com/Sreejarayal7)
