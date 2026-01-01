'use client';
import { useState } from 'react';
import { api } from '@/lib/api';
import { useStore } from '@/lib/store';

interface Message {
  type: 'success' | 'error';
  text: string;
}

export default function CharacterForm() {
  const [formData, setFormData] = useState({
    name: '',
    faction: '',
    motivation: '',
    fears: '',
    relationshipToPlayer: '',
    speechPatterns: '',
    personality: {
      formality: 0,
      aggression: 0,
      honesty: 0,
      friendliness: 0,
    }
  });
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<Message | null>(null);
  const { setCharacters } = useStore();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setMessage(null);
    
    try {
      const characterData = {
        ...formData,
        speechPatterns: formData.speechPatterns
          .split(',')
          .map(s => s.trim())
          .filter(Boolean),
      };
      
      await api.createCharacter(characterData);
      
      // Refresh character list
      const response = await api.getCharacters();
      setCharacters(response.data);
      
      // Reset form
      setFormData({
        name: '',
        faction: '',
        motivation: '',
        fears: '',
        relationshipToPlayer: '',
        speechPatterns: '',
        personality: {
          formality: 0,
          aggression: 0,
          honesty: 0,
          friendliness: 0,
        }
      });
      
      setMessage({ type: 'success', text: 'Character created successfully!' });
    } catch (error) {
      console.error('Error creating character:', error);
      setMessage({ type: 'error', text: 'Failed to create character' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4 max-w-2xl mx-auto p-6 bg-white rounded-lg shadow">
      <h2 className="text-2xl font-bold">Create Character</h2>
      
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
        <label className="block text-sm font-medium mb-1">Name *</label>
        <input
          type="text"
          required
          value={formData.name}
          onChange={(e) => setFormData({...formData, name: e.target.value})}
          className="w-full border rounded px-3 py-2"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Faction</label>
        <input
          type="text"
          value={formData.faction}
          onChange={(e) => setFormData({...formData, faction: e.target.value})}
          className="w-full border rounded px-3 py-2"
          placeholder="e.g., Merchants Guild"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Motivation</label>
        <textarea
          value={formData.motivation}
          onChange={(e) => setFormData({...formData, motivation: e.target.value})}
          className="w-full border rounded px-3 py-2"
          rows={2}
          placeholder="What drives this character?"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Fears</label>
        <textarea
          value={formData.fears}
          onChange={(e) => setFormData({...formData, fears: e.target.value})}
          className="w-full border rounded px-3 py-2"
          rows={2}
          placeholder="What does this character fear?"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Speech Patterns</label>
        <input
          type="text"
          value={formData.speechPatterns}
          onChange={(e) => setFormData({...formData, speechPatterns: e.target.value})}
          className="w-full border rounded px-3 py-2"
          placeholder="Comma-separated: uses metaphors, speaks briefly, formal tone"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">Relationship to Player</label>
        <select
          value={formData.relationshipToPlayer}
          onChange={(e) => setFormData({...formData, relationshipToPlayer: e.target.value})}
          className="w-full border rounded px-3 py-2"
        >
          <option value="">Select...</option>
          <option value="hostile">Hostile</option>
          <option value="neutral">Neutral</option>
          <option value="friendly">Friendly</option>
          <option value="romantic">Romantic</option>
        </select>
      </div>

      <div className="space-y-2">
        <h3 className="font-medium">Personality Scores (-1 to 1)</h3>
        
        {(['formality', 'aggression', 'honesty', 'friendliness'] as const).map(trait => (
          <div key={trait}>
            <label className="block text-sm mb-1 capitalize">{trait}: {formData.personality[trait]}</label>
            <input
              type="range"
              min="-1"
              max="1"
              step="0.1"
              value={formData.personality[trait]}
              onChange={(e) => setFormData({
                ...formData,
                personality: {
                  ...formData.personality,
                  [trait]: parseFloat(e.target.value)
                }
              })}
              className="w-full"
            />
          </div>
        ))}
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 disabled:bg-gray-400"
      >
        {loading ? 'Creating...' : 'Create Character'}
      </button>
    </form>
  );
}