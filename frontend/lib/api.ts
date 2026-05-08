import axios from 'axios';
import type { Character, Dialogue } from '@/types';

export const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = {
  // Health check
  health: () => axios.get(`${API_URL}/health`),
  
  // Characters
  createCharacter: (data: Omit<Character, 'id'>) => 
    axios.post<Character>(`${API_URL}/characters`, data),
  
  getCharacters: () => 
    axios.get<Character[]>(`${API_URL}/characters`),
  
  // Dialogues
  generateDialogue: (data: {
    characterId: string;
    scenario: string;
    targetNodes: number;
  }) => 
    axios.post<Dialogue>(`${API_URL}/dialogues/generate`, data),
  
};