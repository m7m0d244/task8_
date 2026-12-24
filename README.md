# Local AI Developer & Reviewer

## Overview

This project demonstrates coordinated artificial intelligence agents for MLOps Lab 8. Rather than generating code in a single model call, the workflow separates code generation from code review and uses a router to manage the process.

## Components

| Component | Responsibility |
| --- | --- |
| Developer | Uses Qwen2.5 Coder 1.5B to produce or revise Python code. |
| Reviewer | Uses Llama 3.2 3B to provide feedback and approve or reject the code. |
| Supervisor | Selects the next node based on the current state. |
| SQLite checkpointer | Records graph state under a thread ID. |

## Workflow

```mermaid
flowchart LR
    Start([Input]) --> Router{Supervisor}
    Router -->|Code required| C[Developer]
    C --> Router
    Router -->|Needs review| Q[Reviewer]
    Q --> Router
    Router -->|Approved or 3 attempts| Final([Output])
```

The agents communicate through a shared state containing the task, generated code, feedback, approval status and attempt count. Rejected code returns to the developer for correction until approval or the retry limit.

## Run locally

Prerequisites: Python 3.10+, Ollama, and the project source files.

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen2.5-coder:1.5b
ollama pull llama3.2:3b
python main.py
```

The requirements file must include LangGraph, LangChain Ollama and the SQLite checkpointer package.

## Demonstration

Try the prompt:

```text
Create a Python function that checks whether a number is prime.
```

Capture the collaboration for submission:

```powershell
python main.py | Tee-Object execution_log.txt
```

Check the actual approval status in the output; reaching the retry limit does not imply success. Generated code still requires testing.

## Technologies

Python, LangGraph, LangChain, Ollama and SQLite.

## Documentation

- [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
