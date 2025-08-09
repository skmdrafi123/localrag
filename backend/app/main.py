from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api import router as api_router
from backend.core.config import settings

app = FastAPI(
    title="Local RAG API",
    description="An API for a local Retrieval-Augmented Generation system.",
    version="0.1.0",
)

# CORS configuration
origins = [
    "http://localhost",
    "http://localhost:8080",  # Default for Chainlit
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")


app.include_router(api_router, prefix="/api/v1")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.BACKEND_HOST, port=settings.BACKEND_PORT)
