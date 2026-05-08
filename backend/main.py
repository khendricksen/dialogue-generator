from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from prisma import Prisma
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import os
import json
from dotenv import load_dotenv
load_dotenv()
from models import CharacterCreate
from services.character_service import (
    create_character,
    get_all_characters,
    get_character
)
from models import DialogueGenRequest
from services.dialogue_service import generate_dialogue, get_dialogue
from fastapi.responses import Response
from services.dialogue_service import export_to_unity, export_to_csv

# Setup section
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

# Middleware section
# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

# All routes section

@app.get("/")
async def root():
    return {"message": "Dialogue Generator API v1.0"}

#Health
@app.get("/health")
async def health():
    return {"status": "healthy"}

#Characters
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

#Dialogue
@app.post("/dialogues/generate")
@limiter.limit("10/minute")
async def generate_dialogue_route(request: Request, data: DialogueGenRequest):
    try:
        dialogue = await generate_dialogue(
            db,
            data.characterId,
            data.scenario,
            data.targetNodes
        )
        return dialogue
    except Exception as e:
        print(f"Error generating dialogue: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dialogues/{dialogue_id}")
async def get_dialogue_route(dialogue_id: str):
    try:
        return await get_dialogue(db, dialogue_id)
    except Exception as e:
        print(f"Error fetching dialogue: {type(e).__name__}: {e}")
        raise HTTPException(status_code=404, detail=str(e))

@app.get("/dialogues/{dialogue_id}/export/unity")
async def export_unity(dialogue_id: str):
    try:
        dialogue = await get_dialogue(db, dialogue_id)
        nodes = dialogue.nodes
        unity_data = export_to_unity(nodes)
        
        return Response(
            content=json.dumps(unity_data, indent=2),
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename=dialogue_{dialogue_id}.json"
            }
        )
    except Exception as e:
        print(f"Error exporting to Unity: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/dialogues/{dialogue_id}/export/csv")
async def export_csv(dialogue_id: str):
    try:
        dialogue = await get_dialogue(db, dialogue_id)
        nodes = dialogue.nodes
        csv_data = export_to_csv(nodes)
        
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=dialogue_{dialogue_id}.csv"
            }
        )
    except Exception as e:
        print(f"Error exporting to CSV: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Entry point - keep this last
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)