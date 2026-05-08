import { create } from 'zustand';
import type { Character, Dialogue } from '@/types';

interface AppState {
  characters: Character[];
  currentDialogue: Dialogue | null;
  setCharacters: (characters: Character[]) => void;
  setCurrentDialogue: (dialogue: Dialogue | null) => void;
}

export const useStore = create<AppState>((set) => ({
  characters: [],
  currentDialogue: null,
  setCharacters: (characters) => set({ characters }),
  setCurrentDialogue: (dialogue) => set({ currentDialogue: dialogue }),
}));