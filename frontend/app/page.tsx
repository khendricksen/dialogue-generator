import CharacterForm from '@/components/CharacterForm';

export default function Home() {
  return (
    <main className="min-h-screen p-8">
      <h1 className="text-4xl font-bold text-center mb-8">Dialogue Generator</h1>
      <CharacterForm />
    </main>
  );
}