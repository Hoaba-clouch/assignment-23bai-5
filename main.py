import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from routers import auth_router, user_router, resource_router
from middleware.request_middleware import RequestLogMiddleware
from data import database

load_dotenv()

app = FastAPI(
    title="Secure Learning Portal API",
    description="API for managing learning resources with secure authentication and authorization.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Initialize in-memory database
@app.on_event("startup")
async def startup_event():
    database.initialize_data()
    print("FastAPI application started and database initialized.")

# --- CORS Configuration ---
# Get CORS origins from environment variable
CORS_ORIGINS_STR = os.getenv("CORS_ORIGINS", '["http://localhost:3000", "http://127.0.0.1:3000"]')
try:
    CORS_ORIGINS = eval(CORS_ORIGINS_STR) # Safely evaluate list of strings
    if not isinstance(CORS_ORIGINS, list):
        raise ValueError("CORS_ORIGINS must be a list string, e.g., '["http://localhost:3000"]'")
except (SyntaxError, ValueError) as e:
    print(f"Error parsing CORS_ORIGINS: {e}. Using default empty list.")
    CORS_ORIGINS = []

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True, # Required for JWTs in cookies or custom headers
    allow_methods=["*"],    # Allow all methods
    allow_headers=["*"],    # Allow all headers (including Authorization)
)

# --- Custom Middleware for Request ID, Timing, and Logging ---
app.add_middleware(RequestLogMiddleware)

# --- Routers ---
app.include_router(auth_router.router)
app.include_router(user_router.router)
app.include_router(resource_router.router)

# --- Health Check Endpoint ---
@app.get("/health", summary="Check API health status")
async def health_check():
    return {"status": "ok", "message": "Secure Learning Portal API is running smoothly!"}