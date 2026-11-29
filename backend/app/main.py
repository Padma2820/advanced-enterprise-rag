from fastapi import FastAPI

app = FastAPI(
    title="Advanced Enterprise RAG",
    description="Enterprise AI document intelligence platform",
    version="1.0.0"
)


@app.get("/")
async def root():
    return {
        "message": "Advanced Enterprise RAG API is running",
        "status": "success"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy"
    }