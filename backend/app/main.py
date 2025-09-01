from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.database import engine, Base
from .core.logger import log_info
from .api import auth, documents, chat

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize logging
log_info("RAG System API starting up...")

app = FastAPI(
    title="RAG System API",
    description="A RAG system with user auth and doc management",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://127.0.0.1:3000",
        "http://frontend:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)


@app.get("/")
def read_root():
    log_info("Root endpoint accessed")
    return {"message": "RAG System API is running!"}
