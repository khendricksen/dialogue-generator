from anthropic import Anthropic
from prisma import Prisma
import os
import json
import re
from typing import List, Dict, Any
from services.character_service import get_character
from services.prompt_loader import load_prompt, fill_prompt

client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))

def extract_json(text: str) -> str:
    """Extract JSON from a Claude response, handling optional markdown code fence wrapping."""
    pattern = r'```(?:json)?\s*([\s\S]*?)\s*```'
    match = re.search(pattern, text)
    if match:
        return match.group(1).strip()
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
    
    character = await get_character(db, character_id)
    template = load_prompt('dialogue_generation')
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
    
    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}]
        )
        
        content = message.content[0].text
        json_str = extract_json(content)
        dialogue_data = json.loads(json_str)
        
        dialogue = await db.dialogue.create(
            data={
                'characterId': character_id,
                'name': scenario[:50],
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

def export_to_unity(dialogue_nodes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Export dialogue to Unity Dialogue System format."""
    # Player choices are nested in the NPC nodes' response[] so have no ID
    # create sequential IDs so they can be addressed by Unity once exported
    id_map: Dict[str, int] = {}
    counter = 0
    for node in dialogue_nodes:
        id_map[node['id']] = counter
        counter += 1
        for i, _ in enumerate(node.get('responses') or []):
            id_map[f"{node['id']}__choice_{i}"] = counter
            counter += 1
    # Build in two passes, using the id_map to resolve forward references during each entry construction
    entries = []
    for node in dialogue_nodes:
        entries.append({
            "id": id_map[node['id']],
            "actorId": 1,
            "conversantId": 2,
            "dialogueText": node["text"],
            "outgoingLinks": [
                {"destinationDialogueID": id_map[f"{node['id']}__choice_{i}"]}
                for i, _ in enumerate(node.get('responses') or [])
            ]
        })
        for i, response in enumerate(node.get('responses') or []):
            next_id = response['nextNodeId']
            choice_links = [{"destinationDialogueID": id_map[next_id]}] if next_id in id_map else []
            entries.append({
                "id": id_map[f"{node['id']}__choice_{i}"],
                "actorId": 2,
                "conversantId": 1,
                "dialogueText": response["text"],
                "outgoingLinks": choice_links
            })

    return {
        "version": "1.0",
        "actors": [
            {"id": 1, "name": "NPC"},
            {"id": 2, "name": "Player"}
        ],
        "conversations": [{
            "id": 1,
            "dialogueEntries": entries
        }]
    }

def export_to_csv(dialogue_nodes: List[Dict[str, Any]]) -> str:
    """Export dialogue to CSV format."""
    import csv
    from io import StringIO
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Node ID', 'Speaker', 'Text', 'Emotion', 'Next Nodes'])
    
    for node in dialogue_nodes:
        next_nodes = ', '.join(
            f"{node['id']}__choice_{i}" for i, _ in enumerate(node.get('responses') or [])
        )
        writer.writerow([
            node['id'],
            node['speaker'],
            node['text'],
            node.get('emotion', ''),
            next_nodes
        ])
        for i, response in enumerate(node.get('responses') or []):
            writer.writerow([
                f"{node['id']}__choice_{i}",
                'player',
                response['text'],
                response.get('tone', ''),
                response['nextNodeId'],
            ])
    
    return output.getvalue()
