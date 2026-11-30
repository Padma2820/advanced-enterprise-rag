from fastapi import FastAPI
from app.api.routes.auth import router as auth_router
from app.api.routes.users import router as users_router
from app.api.routes.documents import router as documents_router
app = FastAPI(
    title="Advanced Enterprise RAG",
    description="Enterprise AI document intelligence platform",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(documents_router)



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