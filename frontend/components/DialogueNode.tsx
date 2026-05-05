import { memo } from 'react';
import { Handle, Position } from '@xyflow/react';
import type { NodeProps } from '@xyflow/react';

export type DialogueNodeData = {
  speaker: 'npc' | 'player';
  text: string;
  emotion?: string;
}

const DialogueNode = ({ data }: { data: DialogueNodeData }) => {
  const isNpc = data.speaker === 'npc';
  
  return (
    <div className={`px-4 py-3 rounded-lg shadow-lg border-2 max-w-xs ${
      isNpc ? 'bg-blue-50 border-blue-300' : 'bg-green-50 border-green-300'
    }`}>
      <Handle type="target" position={Position.Top} className="w-3 h-3" />
      <div className="text-xs font-semibold mb-1 uppercase">
        {isNpc ? 'NPC' : 'Player Choice'}
        {data.emotion && ` (${data.emotion})`}
      </div>
      <div className="text-sm">{data.text}</div>
      <Handle type="source" position={Position.Bottom} className="w-3 h-3" />
    </div>
  );
};

DialogueNode.displayName = 'DialogueNode';

export default memo(DialogueNode);