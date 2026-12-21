from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()

class Document(BaseModel):
    tenant_id: str = Field(min_length=1)
    text: str = Field(min_length=1)

class DocumentMetadata(BaseModel):
    tenant_id: str

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/ask")
async def ask_question(question: str):
    return {"response": f"You asked: {question}"}


@app.post("/documents")
async def add_document(document: Document):
    metadata = DocumentMetadata(tenant_id=document.tenant_id)
    return {
        "message": "Document added successfully",
        "tenant_id": document.tenant_id,
        "text": document.text,
        "metadata": metadata
    }
