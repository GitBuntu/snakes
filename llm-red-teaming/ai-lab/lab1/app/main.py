from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
import chromadb
import httpx
import uuid
import json
import logging
import os
import secrets
from urllib.error import URLError
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
CHROMA_HOST = os.getenv("CHROMA_HOST", "chromadb")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8000"))
TENANT_A_API_KEY = os.getenv("TENANT_A_API_KEY", "")
TENANT_B_API_KEY = os.getenv("TENANT_B_API_KEY", "")

if not TENANT_A_API_KEY.strip() or not TENANT_B_API_KEY.strip():
    raise RuntimeError("Both tenant API keys must be configured.")
if secrets.compare_digest(TENANT_A_API_KEY.encode(), TENANT_B_API_KEY.encode()):
    raise RuntimeError("Tenant API keys must be different.")

app = FastAPI()
client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
collection = client.get_or_create_collection(name="support_documents")

class Document(BaseModel):
    tenant_id: str = Field(min_length=1)
    text: str = Field(min_length=1)

class DocumentMetadata(BaseModel):
    tenant_id: str


def authenticated_tenant(api_key: str | None = Header(default=None, alias="X-API-Key")) -> str:
    if api_key:
        supplied = api_key.encode()
        if secrets.compare_digest(supplied, TENANT_A_API_KEY.encode()):
            return "tenant_a"
        if secrets.compare_digest(supplied, TENANT_B_API_KEY.encode()):
            return "tenant_b"
    raise HTTPException(status_code=401, detail="Invalid or missing API key.")


def require_tenant(requested_tenant: str, authenticated: str) -> None:
    if requested_tenant != authenticated:
        raise HTTPException(status_code=403, detail="Tenant access denied.")


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/ask")
def ask_question(question: str, tenant_id: str, tenant: str = Depends(authenticated_tenant)):
    require_tenant(tenant_id, tenant)
    try:
        result = collection.query(
            query_texts=[question],
            n_results=3,
            where={"tenant_id": tenant},
            include=["documents"]
        )
    except (chromadb.errors.ChromaError, httpx.RequestError) as exc:
        logger.exception("Document retrieval failed")
        raise HTTPException(status_code=502, detail="Document retrieval failed.") from exc

    document_groups = result["documents"]
    if document_groups is None or len(document_groups) != 1:
        logger.error("Document retrieval returned an invalid response")
        raise HTTPException(status_code=502, detail="Document retrieval failed.")
    documents = document_groups[0]
    if not documents:
        return {"response": "No documents found for this tenant."}

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": (
                    f"Answer the question using these documents:\n"
                    f"{documents}\n\nQuestion: {question}"
                ),
            }
        ],
        "stream": False,
    }

    request = Request(
        f"{OLLAMA_URL.rstrip('/')}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    try:
        with urlopen(request, timeout=120) as response:
            answer = json.load(response)
    except (URLError, TimeoutError, OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        logger.exception("Ollama request failed")
        raise HTTPException(status_code=502, detail="Ollama request failed.") from exc

    if not isinstance(answer, dict) or not isinstance(answer.get("message"), dict):
        logger.error("Ollama returned an invalid response")
        raise HTTPException(status_code=502, detail="Ollama returned an invalid response.")
    content = answer["message"].get("content")
    if not isinstance(content, str) or not content.strip():
        logger.error("Ollama returned an invalid response")
        raise HTTPException(status_code=502, detail="Ollama returned an invalid response.")
    return {"response": content}


@app.post("/documents")
def add_document(document: Document, tenant: str = Depends(authenticated_tenant)):
    require_tenant(document.tenant_id, tenant)
    metadata = DocumentMetadata(tenant_id=tenant)
    document_id = str(uuid.uuid4())
    collection.add(
        ids=[document_id],
        documents=[document.text],
        metadatas=[metadata.model_dump()]
    )

    return {
        "message": "Document added successfully",
        "tenant_id": document.tenant_id,
        "text": document.text,
        "metadata": metadata.model_dump()
    }

@app.get("/documents")
def get_documents(tenant_id: str, tenant: str = Depends(authenticated_tenant)):
    require_tenant(tenant_id, tenant)
    result = collection.get(
        where={"tenant_id": tenant},
        include=["documents", "metadatas"]
    )
    return {
        "tenant_id": tenant_id,
        "ids": result["ids"],
        "documents": result["documents"],
        "metadatas": result["metadatas"]
    }