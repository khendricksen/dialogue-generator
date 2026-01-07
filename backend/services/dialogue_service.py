from anthropic import Anthropic
from prisma import Prisma
import os
import json
import re
from typing import List, Dict, Any
from models import DialogueNode, PlayerResponse
from services.character_service import get_character
from services.prompt_loader import load_prompt, fill_prompt

client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))

def extract_json(text: str) -> str:
    """Extract JSON from markdown code blocks if present."""
    # Try to find JSON in code blocks first
    pattern = r'```(?:json)?\s*([\s\S]*?)\s*```'
    match = re.search(pattern, text)
    if match:
        return match.group(1).strip()
    # Otherwise return as-is (assume raw JSON)
    return text.strip()

def build_character_context(character) -> str:
    """Build a detailed character description for Claude."""
    personality = json.loads(character.personality)
    
    context = f"""Character Profile:
Name: {character.name}
Faction: {character.faction or 'None'}
Motivation: {character.motivation or 'Unknown'}
Fears: {character.fears or 'Unknown'}
Relationship to Player: {character.relationshipToPlayer or 'neutral'}

Personality Traits (scale -1 to 1):
- Formality: {personality.get('formality', 0)}
- Aggression: {personality.get('aggression', 0)}
- Honesty: {personality.get('honesty', 0)}
- Friendliness: {personality.get('friendliness', 0)}

Speech Patterns: {', '.join(character.speechPatterns) if character.speechPatterns else 'Natural speech'}
"""
    return context

async def generate_dialogue(
    db: Prisma,
    character_id: str,
    scenario: str,
    target_nodes: int = 10
):
    """Generate a dialogue tree using Claude."""
    
    # Get character from database
    character = await get_character(db, character_id)
    
    # Load prompt template
    template = load_prompt('dialogue_generation')
    
    # Fill template with character data
    prompt = fill_prompt(
        template,
        name=character.name,
        faction=character.faction or 'None',
        motivation=character.motivation or 'Unknown',
        fears=character.fears or 'Unknown',
        relationship=character.relationshipToPlayer or 'neutral',
        formality=character.personality.get('formality', 0),
        aggression=character.personality.get('aggression', 0),
        honesty=character.personality.get('honesty', 0),
        friendliness=character.personality.get('friendliness', 0),
        speech_patterns=', '.join(character.speechPatterns) if character.speechPatterns else 'Natural speech',
        scenario=scenario,
        target_nodes=target_nodes
    )
    
    # Call Claude API
    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Extract JSON from response (handles markdown code blocks)
        content = message.content[0].text
        json_str = extract_json(content)
        
        # Deserialise JSON
        dialogue_data = json.loads(json_str)
        
        # Save to database
        dialogue = await db.dialogue.create(
            data={
                'characterId': character_id,
                'name': scenario[:50],  # Use first 50 chars of scenario as name
                'nodes': json.dumps(dialogue_data['nodes'])
            }
        )
        
        return dialogue
        
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {type(e).__name__}: {e}")
        raise ValueError(f"Failed to parse dialogue JSON: {e}")
    except Exception as e:
        print(f"Dialogue generation error: {type(e).__name__}: {e}")
        raise ValueError(f"Failed to generate dialogue: {e}")

async def get_dialogue(db: Prisma, dialogue_id: str):
    """Get a dialogue by ID."""
    dialogue = await db.dialogue.find_unique(
        where={'id': dialogue_id},
        include={'character': True}
    )
    if not dialogue:
        raise ValueError(f"Dialogue {dialogue_id} not found")
    return dialogue

async def check_consistency(db: Prisma, dialogue_id: str):
    """Check dialogue for character consistency issues."""
    
    dialogue = await get_dialogue(db, dialogue_id)
    character = dialogue.character
    character_context = build_character_context(character)
    nodes = json.loads(dialogue.nodes)

    # Load and fill template prompt
    prompt = load_prompt(
            'consistency_check',
            character_context=character_context,
            dialogue_json=json.dumps(dialogue.nodes, indent=2)
        )
    
    try:
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",  # Currently using a cheaper model for validation
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )
        
        content = message.content[0].text
        json_str = extract_json(content)
        result = json.loads(json_str)
        
        return result
        
    except Exception as e:
        print(f"Consistency check error: {type(e).__name__}: {e}")
        raise ValueError(f"Failed to check consistency: {e}")