from fastapi import FastAPI
from pydantic import BaseModel, Field
import chromadb
import uuid

app = FastAPI()
client = chromadb.HttpClient(host="chromadb", port=8000) 
collection = client.get_or_create_collection(name="support_documents")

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
def add_document(document: Document):
    metadata = DocumentMetadata(tenant_id=document.tenant_id)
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
async def get_documents(tenant_id: str):
    result = collection.get(
        where={"tenant_id": tenant_id},
        include=["documents", "metadatas"]
    )
    return {
        "tenant_id": tenant_id,
        "ids": result["ids"],
        "documents": result["documents"],
        "metadatas": result["metadatas"]
    }