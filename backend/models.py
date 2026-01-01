from pydantic import BaseModel, Field
from typing import Optional, List

class PersonalityScores(BaseModel):
    formality: float = Field(..., ge=-1, le=1)  # -1 to 1
    aggression: float = Field(..., ge=-1, le=1)
    honesty: float = Field(..., ge=-1, le=1)
    friendliness: float = Field(..., ge=-1, le=1)

class CharacterCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    faction: Optional[str] = Field(None, max_length=100)
    motivation: Optional[str] = Field(None, max_length=500)
    fears: Optional[str] = Field(None, max_length=500)
    personality: PersonalityScores
    speechPatterns: List[str] = Field(default_factory=list, max_items=10)
    relationshipToPlayer: Optional[str] = Field(None, max_length=100)

class PlayerResponse(BaseModel):
    text: str = Field(..., max_length=500)
    nextNodeId: str
    tone: Optional[str] = Field(None, max_length=50)

class DialogueNode(BaseModel):
    id: str
    speaker: str  # "npc" or "player"
    text: str = Field(..., max_length=1000)
    emotion: Optional[str] = Field(None, max_length=50)
    responses: Optional[List[PlayerResponse]] = None

class DialogueGenRequest(BaseModel):
    characterId: str
    scenario: str = Field(..., min_length=10, max_length=1000)
    targetNodes: int = Field(default=10, ge=5, le=50)

class ConsistencyIssue(BaseModel):
    nodeId: str
    severity: str  # "low", "medium", "high"
    description: str
    
class ConsistencyCheckResult(BaseModel):
    issues: List[ConsistencyIssue]
    overallScore: float  # 0-1