import asyncio
import sys
from prisma import Prisma
from services.dialogue_service import build_character_context
from services.character_service import get_character
from services.prompt_loader import load_prompt, fill_prompt


async def test_prompt(character_name: str, scenario: str, target_nodes: int = 10):
    """Generate the exact prompt that would be sent to Claude API, but don't call it."""
    
    db = Prisma()
    await db.connect()
    
    # Find character by name
    character = await db.character.find_first(
        where={'name': {'contains': character_name}}
    )
    
    if not character:
        print(f"❌ Character '{character_name}' not found")
        await db.disconnect()
        return
    
    # Load prompt template (same as production code)
    template = load_prompt('dialogue_generation')
    
    # Fill template (same as production code)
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
    
    # Print the prompt
    print("=" * 80)
    print("PROMPT THAT WOULD BE SENT TO CLAUDE API")
    print("=" * 80)
    print(prompt)
    print("=" * 80)
    print("\nCopy the prompt above and paste into Claude chat for testing")
    print(f"Character: {character.name}")
    print(f"Prompt file: prompts/dialogue_generation.txt")
    print(f"Target nodes: {target_nodes}")
    print(f"Model: claude-sonnet-4-20250514")
    print("=" * 80)
    
    await db.disconnect()

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python test_prompt.py <character_name> <scenario> [target_nodes]")
        print("\nExample:")
        print('  python test_prompt.py "Merchant Tom" "Player asks about rare healing potion" 10')
        sys.exit(1)
    
    character_name = sys.argv[1]
    scenario = sys.argv[2]
    target_nodes = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    
    asyncio.run(test_prompt(character_name, scenario, target_nodes))