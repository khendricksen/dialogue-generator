# Dialogue Generator

> Define your NPC traits, describe your desired scenario and export a branching dialogue tree for use in your chosen engine.

![Character form](./screenshots/character-form.png)
*Defining a sailor NPC named 'Bonesy'*

## What it does

NPC conversations can be one of the most immersive ways to build your world in RPGs, and I wanted to see how well an AI tool could assist in the process of writing them. You define a character's traits, describe your desired scenario, and a branching dialogue tree is generated and visualised, exportable to Unity JSON or CSV.

## How it works

### 1. Pick a character and describe a scenario

![Generate dialogue form](./screenshots/generate-dialogue.png)
*Asking Bonesy about finding work at the docks*

Select a saved character from the dropdown. Enter a scenario (free text) — a sentence or short paragraph to prompt the conversation. The `targetNodes` variable applies a soft cap on tree size so it avoids generating trees too large and burning through API credits.

### 2. Get back a branching tree

![Generated dialogue tree](./screenshots/dialogue-tree.png)
*Dialogue tree generated for a conversation with Bonesy, showing player choices and converging paths*

The tree visualises the output, showing NPC nodes in blue and player choices in green. Edges show dialogue flow, and paths can converge — multiple player choices leading to the same NPC response. The buttons below allow export (direct download) in either Unity JSON or CSV format. Sample exports live in the [`examples/`](./examples/) folder.

## Tech stack

- **Frontend**: Next.js 16 (React 19), TypeScript, Tailwind v4, Zustand for state, React Flow + Dagre for the dialogue tree canvas and auto-layout, axios for API calls.
- **Backend**: FastAPI (Python 3.12), Prisma ORM over PostgreSQL, Pydantic for request validation, slowapi for rate limiting.
- **AI**: Claude (Sonnet 4 via Anthropic API). Prompts live as plain-text files in `backend/prompts/` and are loaded at runtime — see [design notes](#design-notes) for why.

## Running it locally

### Prerequisites

- Python 3.12 (3.14 is too new for some deps — `pyenv` recommended if you're juggling versions)
- Node 20+ (`nvm` recommended)
- PostgreSQL 14+ running locally
- An Anthropic API key — get one from [the Anthropic Console](https://platform.anthropic.com)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Open .env and fill in ANTHROPIC_API_KEY and DATABASE_URL

# Set up the database
prisma generate
prisma db push
# Run the API on http://localhost:8000
uvicorn main:app --reload --port 8000
```

### Frontend

In a second terminal:

```bash
cd frontend
npm install
cp .env.example .env.local
# Optional: change NEXT_PUBLIC_API_URL if the backend isn't on :8000
npm run dev
# Open http://localhost:3000
```

## Examples

Sample exports from a generated dialogue live in the [`examples/`](./examples/) folder:

- [`sailor-bonesy.unity.json`](./examples/sailor-bonesy.unity.json) — Unity Dialogue System format
- [`sailor-bonesy.csv`](./examples/sailor-bonesy.csv) — flat CSV with one row per NPC node and player choice

Both contain the same conversation: Bonesy responding to a question about work at the docks, in different formats.

## Design notes

A few decisions worth surfacing — choices I made, things I tried and dropped, conventions I picked.

### Synthesising player choice nodes

Claude returns the data with the player responses nested within their respective NPC node. Because of this, choices are completely anonymous inside their parent NPC node, with no ID. This means they never reach the exports or canvas as a top-level entity. If we synthesise IDs for them (`{parent}__choice_{i}`), the player choices become standalone nodes in the canvas and exports, equal to the NPC nodes in hierarchy. By doing this, it keeps the internal model ergonomic, but the render and export layers project it into the shape engines expect. This split is the same shape as ink, Yarn Spinner, and Twine use.

### Why I shelved a consistency checker

Originally, the plan was to have Claude review its own output for character consistency, then flag deviations. After building and running the checker, I found the output to not justify the noise created — most generated dialogues were already consistent enough. Scoring the consistency was also weak, as trying to assign a value to something with a subjective nature added complexity that just wasn't needed at this level of implementation. So I shelved it, removing the code and prompt file. There may be value for a feature like this in the future: if the dialogues grow in complexity — such as multi-character scenes or components (see [future additions](#future-additions) for more on this) then consistency checking may prove more valuable, especially with more objective content to check against.

### Prompts as plain-text files

Prompts live in [`/backend/prompts`](./backend/prompts/) as plain .txt files. They are loaded at runtime via a small `prompt_loader`. By implementing prompts in this way, it lets me iterate on prompt wording without redeploying or touching any Python. In early development, I used Claude.ai chat (rather than the API) to validate a `test_prompt.py` so I could dry-run prompt structure without any API credit expenditure — a workflow that only works if the prompt is text that can be pasted into another tool.

## Future additions

Some directions I'm taking the tool, and some thoughts on where the underlying idea could reach beyond that.

### Components system (next addition)

Components will be defined entities: people, places, items, factions, questlines. They get tagged in the dialogue prompt and referenced by Claude in the generated output. At the moment, v0.1 of this tool generates dialogue in complete isolation; a real authoring tool needs continuity — NPCs should know about people, places and items in their world, and reference questlines etc. Design questions this opens up:
- How do components get injected into the prompt without blowing up token usage?
- How does the reference syntax work?
- How do you keep generated dialogue referencing components that actually exist?

### Other extensions I'm considering

- Inline editing of generated dialogue trees directly on the canvas, turning the viewer into an authoring tool.
- Multi-character / NPC-to-NPC scenes. This would require an additional prompt and a small data model extension.
- Stateful branches: generating choices which may be gated by player history or world flags.
- Iterative regeneration to allow partial regeneration with prompts ("make this more serious" or "tone down aggression on node 5") but preserve the conversation context.

### Where the underlying idea could reach

- Tabletop RPG preparation tooling, allowing GMs to generate NPC encounters.
- E-learning / language learning roleplay.
- Runtime NPC interactions where players type free-text responses and NPCs reply within the constraints of their personality and knowledge — what they reveal varies with how the player approaches them.

## License

[MIT](./LICENSE)