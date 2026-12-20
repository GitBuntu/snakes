from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/ask")
async def ask_question(question: str):
    return {"response": f"You asked: {question}"}
