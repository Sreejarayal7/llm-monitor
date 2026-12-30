# LLM Monitor

### Monitoring, Evaluation, and Reliability for Large Language Model Applications

A Python-based project for tracking LLM response quality, latency, provider failures, and potential hallucinations across multiple providers.

**Built with Python, FastAPI, MongoDB, and LLM APIs.**

---

## Overview

LLM Monitor is designed to help developers observe and evaluate LLM behavior without disrupting application workflows. It provides a common interface for interacting with different providers and supports fallback handling when a provider fails.

## Features

- Multi-provider support for OpenAI, Gemini, and Groq
- Unified response interface
- Provider fallback mechanism
- Response quality and latency monitoring
- Hallucination indicators and evaluation support
- Backend API built with FastAPI
- Database integration for monitoring records

## Tech Stack

- **Language:** Python
- **Backend:** FastAPI
- **LLM Providers:** OpenAI, Gemini, Groq
- **Database:** MongoDB
- **AI / NLP Tools:** ChromaDB, Sentence Transformers, PyTorch

## How It Works

1. An application sends a request through the unified response interface.
2. The system calls the configured LLM provider.
3. If the primary provider fails, the system can attempt another provider.
4. Response information such as quality indicators, latency, and provider status can be monitored.
5. The collected information can help developers evaluate system behavior and identify reliability issues.

## Project Structure

```text
llm-monitor/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── monitor.py
│   │   ├── hallucination.py
│   │   ├── db.py
│   │   └── __init__.py
│   ├── demo_rag/
│   ├── static/
│   ├── templates/
│   ├── Dockerfile
│   └── requirements.txt
├── requirements.txt
└── README.md
```

### Core Modules

- **main.py:** Main application entry point.
- **monitor.py:** LLM monitoring functionality.
- **hallucination.py:** Logic for identifying potential hallucinations.
- **db.py:** Database operations and storage.
- **demo_rag/:** Demo application demonstrating RAG-related functionality.
- **static/ and templates/:** Frontend assets and templates.
- **Dockerfile:** Container configuration for deployment.



## Purpose

The project explores practical approaches to monitoring LLM applications, handling provider failures, and identifying potential response reliability issues.

## Future Improvements

- More comprehensive automated evaluation
- Improved hallucination detection
- Monitoring dashboard
- Detailed provider performance comparisons
- Expanded logging and analytics

## Author

Sreeja Rayal

[GitHub Profile](https://github.com/Sreejarayal7)
