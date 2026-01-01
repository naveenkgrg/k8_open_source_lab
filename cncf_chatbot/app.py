import json
import os
import pathlib
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

# Optional: local LLM via GPT4All
try:
    from gpt4all import GPT4All
    GPT4ALL_AVAILABLE = True
except (ImportError, OSError):
    GPT4ALL_AVAILABLE = False


# ----------------------
# Configuration
# ----------------------

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
KNOWLEDGE_FILE = BASE_DIR / "cncf_chatbot" / "cncf_knowledge_2025_12.json"

# Model name and path for GPT4All, adjust to your environment
GPT4ALL_MODEL_NAME = os.environ.get("GPT4ALL_MODEL_NAME", "ggml-gpt4all-j-v1.3-groovy.bin")
GPT4ALL_MODEL_PATH = os.environ.get("GPT4ALL_MODEL_PATH", str(BASE_DIR / "models"))

USE_LLM = os.environ.get("USE_LLM", "true").lower() == "true"


# ----------------------
# Data models
# ----------------------

class ChatRequest(BaseModel):
    question: str


class RetrievedItem(BaseModel):
    source: str
    title: str
    snippet: str
    more_info: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    retrieved: List[RetrievedItem]


# ----------------------
# Knowledge loading and retrieval
# ----------------------

def load_knowledge(path: pathlib.Path) -> Dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Knowledge file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def flatten_knowledge(knowledge: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Flatten the structured JSON into a list of entries:
    each entry has: source, title, text, more_info.
    This keeps retrieval logic simple for a bootcamp setting.
    """
    entries: List[Dict[str, Any]] = []

    # general_overview
    if "general_overview" in knowledge:
        entries.append({
            "source": "general_overview",
            "title": "CNCF Overview",
            "text": knowledge["general_overview"].get("summary", ""),
            "more_info": knowledge["general_overview"].get("more_info")
        })

    # key_events
    for item in knowledge.get("key_events", []):
        entries.append({
            "source": "key_events",
            "title": item.get("name", "Event"),
            "text": item.get("summary", ""),
            "more_info": item.get("more_info")
        })

    # internships_and_mentorships
    if "internships_and_mentorships" in knowledge:
        entries.append({
            "source": "internships_and_mentorships",
            "title": "Internships and Mentorships",
            "text": knowledge["internships_and_mentorships"].get("summary", ""),
            "more_info": knowledge["internships_and_mentorships"].get("more_info")
        })

    # ways_to_connect
    for item in knowledge.get("ways_to_connect", []):
        entries.append({
            "source": "ways_to_connect",
            "title": item.get("name", "Way to connect"),
            "text": item.get("summary", ""),
            "more_info": item.get("more_info")
        })

    # recommended_projects
    for item in knowledge.get("recommended_projects", []):
        entries.append({
            "source": "recommended_projects",
            "title": item.get("name", "Project"),
            "text": item.get("summary", ""),
            "more_info": item.get("more_info")
        })

    # faqs
    for faq in knowledge.get("faqs", []):
        q = faq.get("question", "").strip()
        entries.append({
            "source": "faqs",
            "title": f"FAQ: {q}" if q else "FAQ",
            "text": faq.get("answer", ""),
            "more_info": faq.get("more_info")
        })

    return entries


def score_entry(question: str, entry: Dict[str, Any]) -> int:
    """
    Very simple keyword overlap scoring between the question and the entry text.
    This is intentionally simple for teaching purposes.
    """
    q_tokens = set(question.lower().split())
    corpus = (entry.get("title", "") + " " + entry.get("text", "")).lower()
    return sum(1 for t in q_tokens if t in corpus)


def retrieve_top_k(question: str,
                   entries: List[Dict[str, Any]],
                   k: int = 3) -> List[Dict[str, Any]]:
    scored = [(score_entry(question, e), e) for e in entries]
    scored.sort(key=lambda x: x[0], reverse=True)
    top = [e for score, e in scored if score > 0][:k]
    # If everything scored 0, still return a couple of generic entries
    if not top:
        top = entries[: min(k, len(entries))]
    return top


# ----------------------
# LLM integration
# ----------------------

class LocalLLM:
    def __init__(self):
        self.model = None
        if USE_LLM and GPT4ALL_AVAILABLE:
            # Lazy initialization; do not load heavy model at import time
            model_dir = pathlib.Path(GPT4ALL_MODEL_PATH)
            model_dir.mkdir(parents=True, exist_ok=True)
            self.model = GPT4All(GPT4ALL_MODEL_NAME, model_path=str(model_dir))
        else:
            self.model = None

    def generate(self, prompt: str) -> str:
        if self.model is None:
            return ""
        return self.model.generate(prompt, max_tokens=512)


llm = LocalLLM()


def build_prompt(question: str, retrieved: List[Dict[str, Any]]) -> str:
    context_blocks = []
    for idx, item in enumerate(retrieved, start=1):
        block = f"[{idx}] {item['title']}:\n{item['text']}"
        context_blocks.append(block)

    context_text = "\n\n".join(context_blocks)

    prompt = f"""
You are a helpful assistant specialised in the Cloud Native Computing Foundation (CNCF) ecosystem.
Use only the context below to answer the user's question. If the context is insufficient, say that
you are not certain and suggest that the user visit the CNCF website or project documentation.

Context:
{context_text}

Question:
{question}

Answer clearly, in a few concise paragraphs, tailored for a beginner.
"""
    return prompt.strip()


def build_rag_answer(question: str, retrieved: List[Dict[str, Any]]) -> str:
    lines = [
        "Here is what I found in the CNCF knowledge base:",
        "",
    ]
    for item in retrieved:
        title = item.get("title", "Entry")
        text = item.get("text", "").strip()
        if not text:
            continue
        lines.append(f"- {title}: {text}")
        more_info = item.get("more_info")
        if more_info:
            lines.append(f"  More info: {more_info}")
    if len(lines) == 2:
        lines.append("No relevant entries were found in the local JSON file.")
    return "\n".join(lines)


# ----------------------
# FastAPI application
# ----------------------

app = FastAPI(title="CNCF Knowledge Chatbot")
app.mount("/static", StaticFiles(directory=BASE_DIR / "cncf_chatbot" / "static"), name="static")

# Load knowledge at startup
knowledge_data = load_knowledge(KNOWLEDGE_FILE)
knowledge_entries = flatten_knowledge(knowledge_data)


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "knowledge_entries": str(len(knowledge_entries))}


@app.get("/")
def ui() -> FileResponse:
    return FileResponse(BASE_DIR / "cncf_chatbot" / "static" / "index.html")


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question must not be empty.")

    retrieved_raw = retrieve_top_k(question, knowledge_entries, k=3)
    prompt = build_prompt(question, retrieved_raw)
    answer_text = llm.generate(prompt) if USE_LLM else ""
    if not answer_text:
        answer_text = build_rag_answer(question, retrieved_raw)

    retrieved_items = [
        RetrievedItem(
            source=item.get("source", ""),
            title=item.get("title", ""),
            snippet=item.get("text", "")[:400],
            more_info=item.get("more_info")
        )
        for item in retrieved_raw
    ]

    return ChatResponse(answer=answer_text, retrieved=retrieved_items)
