from prisma import Prisma
from models import CharacterCreate, PersonalityScores
import json

async def create_character(db: Prisma, data: CharacterCreate):
    """Create a new character in the database."""
    character = await db.character.create(
        data={
            'name': data.name,
            'faction': data.faction,
            'motivation': data.motivation,
            'fears': data.fears,
            'personality': json.dumps(data.personality.model_dump()),
            'speechPatterns': data.speechPatterns,
            'relationshipToPlayer': data.relationshipToPlayer,
        }
    )
    return character

async def get_all_characters(db: Prisma):
    """Get all characters."""
    return await db.character.find_many(
        order={'createdAt': 'desc'}
    )

async def get_character(db: Prisma, character_id: str):
    """Get a single character by ID."""
    character = await db.character.find_unique(
        where={'id': character_id}
    )
    if not character:
        raise ValueError(f"Character {character_id} not found")
    return character