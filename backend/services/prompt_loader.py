from pathlib import Path

PROMPTS_DIR = Path(__file__).parent.parent / 'prompts'

def load_prompt(name: str) -> str:
    """Load a prompt template from the prompts directory."""
    prompt_path = PROMPTS_DIR / f"{name}.txt"
    
    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt template not found: {prompt_path}")
    
    return prompt_path.read_text()

def fill_prompt(template: str, **kwargs) -> str:
    """Fill a prompt template with values."""
    return template.format(**kwargs)