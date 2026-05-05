'use client';
import { useState, useEffect } from 'react';
import { isAxiosError } from 'axios';
import CharacterForm from '@/components/CharacterForm';
import DialogueCanvas from '@/components/DialogueCanvas';
import { api, API_URL } from '@/lib/api';
import { useStore } from '@/lib/store';

interface Message {
  type: 'success' | 'error';
  text: string;
}

export default function Home() {
  const { characters, setCharacters, currentDialogue, setCurrentDialogue } = useStore();
  const [selectedCharacter, setSelectedCharacter] = useState<string>('');
  const [scenario, setScenario] = useState('');
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<Message | null>(null);

  useEffect(() => {
    // Load characters on mount
    api.getCharacters().then(res => setCharacters(res.data));
  }, [setCharacters]);

  const handleGenerate = async () => {
    if (!selectedCharacter || !scenario) {
      setMessage({ type: 'error', text: 'Please select a character and enter a scenario' });
      return;
    }
    
    setLoading(true);
    setMessage(null);
    try {
      const response = await api.generateDialogue({
        characterId: selectedCharacter,
        scenario,
        targetNodes: 10,
      });
      
      const dialogue = {
        ...response.data,
        nodes: response.data.nodes
      };
      
      setCurrentDialogue(dialogue);
      setMessage({ type: 'success', text: 'Dialogue generated successfully!' });
    } catch (err) {
      let errorMessage = 'Failed to generate dialogue';
      if (isAxiosError(err)) {
        errorMessage = err.response?.data?.detail || errorMessage;
      }
      console.error('Failed to generate dialogue:', err);
      setMessage({ type: 'error', text: errorMessage });
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen p-8 bg-slate-50 text-slate-900">
      <h1 className="text-4xl font-bold text-center mb-8">Dialogue Generator</h1>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
        <div>
          <h2 className="text-2xl font-bold mb-4">Create Character</h2>
          <CharacterForm />
        </div>
        
        <div>
          <h2 className="text-2xl font-bold mb-4">Generate Dialogue</h2>
          <div className="space-y-4 bg-white p-6 rounded-lg shadow">
            {message && (
              <div className={`px-4 py-3 rounded mb-4 ${
                message.type === 'success'
                  ? 'bg-green-100 border border-green-400 text-green-700'
                  : 'bg-red-100 border border-red-400 text-red-700'
              }`}>
                {message.text}
              </div>
            )}
            
            <div>
              <label className="block text-sm font-medium mb-1">Select Character</label>
              <select
                value={selectedCharacter}
                onChange={(e) => setSelectedCharacter(e.target.value)}
                className="w-full border rounded px-3 py-2"
              >
                <option value="">Choose a character...</option>
                {characters.map(char => (
                  <option key={char.id} value={char.id}>{char.name}</option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium mb-1">Scenario</label>
              <textarea
                value={scenario}
                onChange={(e) => setScenario(e.target.value)}
                className="w-full border rounded px-3 py-2"
                rows={3}
                placeholder="e.g., Player asks about missing merchant shipment"
              />
            </div>
            
            <button
              onClick={handleGenerate}
              disabled={loading || !selectedCharacter || !scenario}
              className="w-full bg-green-600 text-white py-2 rounded hover:bg-green-700 disabled:bg-gray-400"
            >
              {loading ? 'Generating...' : 'Generate Dialogue'}
            </button>
          </div>
        </div>
      </div>
      
      {currentDialogue && (
        <div>
          <h2 className="text-2xl font-bold mb-4">Dialogue Tree</h2>
          <DialogueCanvas dialogue={currentDialogue} />
          
          <div className="mt-4 flex gap-4">
            <button
              onClick={() => {
                window.open(
                  `${API_URL}/dialogues/${currentDialogue.id}/export/unity`,
                  '_blank'
                );
              }}
              className="bg-purple-600 text-white px-4 py-2 rounded hover:bg-purple-700"
            >
              Export to Unity JSON
            </button>
            
            <button
              onClick={() => {
                window.open(
                  `${API_URL}/dialogues/${currentDialogue.id}/export/csv`,
                  '_blank'
                );
              }}
              className="bg-purple-600 text-white px-4 py-2 rounded hover:bg-purple-700"
            >
              Export to CSV
            </button>
          </div>
        </div>
      )}
    </main>
  );
}