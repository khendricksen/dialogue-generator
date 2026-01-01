from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from prisma import Prisma
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import os
from dotenv import load_dotenv
from models import CharacterCreate
from services.character_service import (
    create_character,
    get_all_characters,
    get_character
)

load_dotenv()

db = Prisma()

# Rate limiter setup - uses client IP address to track requests
limiter = Limiter(key_func=get_remote_address)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await db.connect()
    print("Database connected")
    yield
    # Shutdown
    await db.disconnect()
    print("Database disconnected")

app = FastAPI(lifespan=lifespan)

# Register rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

@app.get("/")
async def root():
    return {"message": "Dialogue Generator API v1.0"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

@app.post("/characters")
async def create_character_route(data: CharacterCreate):
    try:
        character = await create_character(db, data)
        return character
    except Exception as e:
        print(f"Error creating character: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/characters")
async def get_characters_route():
    try:
        return await get_all_characters(db)
    except Exception as e:
        print(f"Error fetching characters: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/characters/{character_id}")
async def get_character_route(character_id: str):
    try:
        return await get_character(db, character_id)
    except Exception as e:
        print(f"Error fetching character: {type(e).__name__}: {e}")
        raise HTTPException(status_code=404, detail=str(e))