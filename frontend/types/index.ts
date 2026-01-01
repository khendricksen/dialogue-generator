export interface PersonalityScores {
  formality: number;
  aggression: number;
  honesty: number;
  friendliness: number;
}

export interface Character {
  id: string;
  name: string;
  faction?: string;
  motivation?: string;
  fears?: string;
  personality: PersonalityScores;
  speechPatterns: string[];
  relationshipToPlayer?: string;
}

export interface PlayerResponse {
  text: string;
  nextNodeId: string;
  tone?: string;
}

export interface DialogueNode {
  id: string;
  speaker: 'npc' | 'player';
  text: string;
  emotion?: string;
  responses?: PlayerResponse[];
}

export interface Dialogue {
  id: string;
  characterId: string;
  name: string;
  nodes: DialogueNode[];
}