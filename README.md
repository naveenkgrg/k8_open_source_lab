# CNCF Contribution Accelerator

The CNCF Contribution Accelerator is a structured learning and hands-on practice framework that introduces participants to Kubernetes, cloud-native concepts, open source contribution workflows, and practical CNCF project exercises.

## Objectives
- Provide a set of guided labs on Kubernetes fundamentals.
- Enable participants to deploy and work with CNCF projects such as Prometheus and OpenCost.
- Demonstrate how to run lightweight AI agents inside Kubernetes.
- Offer a clear and simple path for making initial contributions to CNCF open-source projects.
- Support academic and industry bootcamps focused on employability and foundational cloud-native skills.

## Repository Structure
- `01-k8s-basics-lab`: Kubernetes fundamentals lab instructions.
- `02-prometheus-monitoring-lab`: Prometheus deployment and alerting lab.
- `03-opencost-lab`: OpenCost installation guide and exercises.
- `04-ai-agent-on-k8s`: AI agent and lightweight LLM manifests plus RAG notes.
- `05-contributing-to-cncf-projects`: Contribution guides and issue-finding tips.
- `cncf_chatbot`: FastAPI chatbot service with knowledge JSON.
- `scripts`: Helper scripts for maintenance tasks.
## How to Use This Repository
This repository is designed for self-study learners, bootcamp instructors, students, and early-career professionals preparing for cloud-native roles. Each lab folder contains step-by-step instructions, manifests, and reference examples.

## Technologies Used
- Kubernetes (kubectl, Deployments, Services, ConfigMaps)
- Docker (container builds for the chatbot)
- FastAPI + Uvicorn (CNCF chatbot API)
- Python 3.10 (agent + chatbot runtime)
- GPT4All (optional local LLM for the chatbot)

## Common Commands
- `kubectl apply -f <manifest>`: deploy Kubernetes manifests.
- `kubectl get pods -l <label>`: list pods by label.
- `kubectl logs -l <label>`: fetch logs by label.
- `kubectl exec -i <pod-or-deploy> -- <cmd>`: run a command in a pod.
- `python -m uvicorn cncf_chatbot.app:app --host 0.0.0.0 --port 8000`: run the chatbot API locally.
- `docker build -t cncf-chatbot -f cncf_chatbot/Dockerfile .`: build the chatbot image.
- `docker run --rm -p 8000:8000 cncf-chatbot`: run the chatbot container locally.

## CNCF Chatbot Installation
The `cncf_chatbot` service is a FastAPI app that serves a `/chat` endpoint backed by a simple retrieval layer and optional local LLM.

### Option 1: Run locally (Python)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app:app --host 0.0.0.0 --port 8000
```

Verify it is running:
```bash
curl http://localhost:8000/health
```

Send a chat request:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"What is CNCF?"}'
```

### Option 2: Run with Docker
Build and run the container from the repository root:
```bash
docker build -t cncf-chatbot -f cncf_chatbot/Dockerfile .
docker run --rm -p 8000:8000 cncf-chatbot
```

Verify it is running:
```bash
curl http://localhost:8000/health
```

Send a chat request:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"How can I get involved with CNCF?"}'
```

### Optional: Enable Local LLM
By default, the app runs with `USE_LLM=true`. If the GPT4All model is not present, it falls back to a canned response.
To force retrieval-only mode:

```bash
export USE_LLM=false
```

To use GPT4All, place the model file in a local folder and set:
```bash
export GPT4ALL_MODEL_PATH=/path/to/models
export GPT4ALL_MODEL_NAME=ggml-gpt4all-j-v1.3-groovy.bin
```

### Data Refresh (Monthly)
The chatbot uses a versioned knowledge file stored next to the code:
`cncf_chatbot/cncf_knowledge_YYYY_MM.json`.

Recommended update flow:
1) Copy the latest file to a new month (keep older versions for history).
2) Update the JSON with the new information.
3) Update `KNOWLEDGE_FILE` in `cncf_chatbot/app.py` to point to the new file.
4) Commit the new file and the path change together.

Codex update prompt (paste into a request when you want the next update):
```
Please update the CNCF chatbot knowledge base.
- Source the latest CNCF updates for this month.
- Append new items to the JSON in the same schema.
- Save as cncf_chatbot/cncf_knowledge_YYYY_MM.json.
- Update cncf_chatbot/app.py to point to the new file.
```

Helper script:
```bash
python scripts/update_knowledge.py 2026_01
```

## Contribution
Enhancements, corrections, and additional labs are welcome. Fork the repository and submit a pull request with your improvements.
