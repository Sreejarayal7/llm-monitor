## Dashboard Preview

![LLM Monitor Dashboard](llm-monitor-main/docs/dashboard1.png)

LLM Monitor tracks API usage, estimated cost, latency, and grounding risk
through a real-time monitoring dashboard.
# LLM Monitor

A monitoring dashboard for LLM-powered RAG applications that tracks API costs, response latency, token usage, and potentially unsupported claims.

Built with Python, FastAPI, SQLAlchemy, and Groq, the project provides a centralized way to inspect LLM interactions and monitor application performance.

## Overview

LLM Monitor combines a RAG question-answering application with a monitoring layer that records information about model requests, generated responses, token usage, estimated costs, and latency.

It also includes a lightweight grounding checker that identifies factual claims in generated responses that cannot be found in the retrieved context.

The project focuses on making LLM application behavior easier to inspect, evaluate, and understand.

## Features

- LLM generation using Groq API
- Llama model support
- Input and output token tracking
- API cost estimation based on model pricing
- Retrieval, generation, and total latency measurement
- Average, P50, and P95 latency statistics
- Context-based grounding checks
- Unsupported factual claim extraction
- Hallucination risk scoring and flagging
- Persistent request logging using SQLAlchemy
- SQLite database by default
- Configurable database connection through `DATABASE_URL`
- FastAPI monitoring endpoints
- HTML dashboard with monitoring statistics
- Health check endpoint

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python |
| API Framework | FastAPI |
| LLM Provider | Groq |
| Models | Llama 3.1 8B Instant, Llama 3.3 70B Versatile |
| Database | SQLite |
| ORM | SQLAlchemy |
| Frontend | HTML, CSS, JavaScript, Jinja2 |
| Configuration | Python dotenv |
| Deployment Support | Docker |

## Architecture

```text
User Query
    |
    v
FastAPI Application
    |
    v
RAG Application
    |
    v
Groq LLM Generation
    |
    v
Monitoring Wrapper
    |
    +---------------------+
    |                     |
    v                     v
Cost & Latency       Grounding Check
Tracking             Against Context
    |                     |
    +----------+----------+
               |
               v
        SQLAlchemy Logging
               |
               v
          SQLite Database
               |
               v
     Monitoring Dashboard
```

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

## Monitoring Metrics

The application records and exposes:

- Model name and application identifier
- User query and generated response
- Retrieved context
- Input and output token counts
- Estimated API cost in USD
- Retrieval latency
- Generation latency
- Total response latency
- Hallucination risk score
- Hallucination flag
- Unsupported claims
- Detection method

The dashboard statistics include total calls, accumulated cost, average latency, P50 and P95 latency, flagged responses, and recent performance trends.

## Hallucination Detection

The grounding checker uses a lightweight, explainable approach rather than making an additional LLM call.

It extracts selected factual patterns from model responses, including:

- Flight codes
- Gate numbers
- Times
- Money amounts
- Percentages and weights
- Airport codes
- Aircraft registration codes

Each extracted claim is checked against the retrieved context provided to the model.

Claims that are not found in the context are marked as unsupported.

The risk score is calculated as:

`Unsupported Claims / Total Claims Checked`

Responses are flagged when the calculated score reaches the configured threshold.

**Note:** This is a heuristic grounding check, not a definitive hallucination detector. A claim missing from the retrieved context may still be correct.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serves the monitoring dashboard |
| POST | `/api/ask` | Sends a query to the RAG application |
| GET | `/api/logs` | Retrieves recorded LLM interactions |
| GET | `/api/stats` | Returns aggregated monitoring statistics |
| GET | `/health` | Checks application health |

## Cost Calculation

The monitoring wrapper estimates API costs using recorded input and output token counts and a configurable pricing table.

The calculation is based on:

`Input Token Cost + Output Token Cost`

The pricing table is maintained in the monitoring module and should be updated when provider pricing changes.

## Database

The project uses SQLite by default for simple local development.

The database stores LLM interaction records, including response details, token usage, estimated cost, latency, retrieved context, and grounding results.

The database connection can be configured using the `DATABASE_URL` environment variable, allowing other SQLAlchemy-supported databases to be used without changing the model definitions.

## Setup

### Prerequisites

- Python 3.10 or newer
- pip
- Groq API key

### Clone the Repository

```bash
git clone https://github.com/Sreejarayal7/llm-monitor.git
cd llm-monitor
```

### Install Dependencies

```bash
pip install -r backend/requirements.txt
```

### Configure Environment Variables

Create a `.env` file with the required configuration:

```env
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=sqlite:///./monitor.db
```

The database URL is optional because SQLite is configured as the default.

### Run the Application

From the repository root:

```bash
uvicorn backend.app.main:app --reload
```

If your package structure requires running from the backend directory:

```bash
cd backend
uvicorn app.main:app --reload
```

### Access the Application

Dashboard:

http://127.0.0.1:8000/

API Documentation:

http://127.0.0.1:8000/docs

Health Check:

http://127.0.0.1:8000/health

## Limitations

- Grounding checks identify potentially unsupported claims, not proven hallucinations.
- Detection depends on the patterns extracted and the retrieved context provided.
- API costs are estimates based on the configured pricing table.
- Monitoring accuracy depends on the underlying RAG pipeline and logging implementation.

## Author

Sreeja Rayal

[GitHub](https://github.com/Sreejarayal7)

