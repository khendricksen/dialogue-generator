'use client';
import { useCallback, useEffect } from 'react';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  Node,
  Edge,
  useNodesState,
  useEdgesState,
  BackgroundVariant,
} from '@xyflow/react';
import dagre from '@dagrejs/dagre';
import DialogueNode, { DialogueNodeData } from './DialogueNode';
import '@xyflow/react/dist/style.css';
import type { DialogueNode as DialogueNodeType } from '@/types';

const nodeTypes = {
  dialogue: DialogueNode,
};

interface DialogueCanvasProps {
  dialogue: {
    nodes: DialogueNodeType[];
  };
}

function getLayoutedElements(nodes: Node<DialogueNodeData>[], edges: Edge[]) {
  const dagreGraph = new dagre.graphlib.Graph();
  dagreGraph.setDefaultEdgeLabel(() => ({}));
  dagreGraph.setGraph({ 
    rankdir: 'TB',
    ranksep: 120,
    nodesep: 100
  });

  nodes.forEach((node) => {
    dagreGraph.setNode(node.id, { width: 250, height: 120 });
  });

  edges.forEach((edge) => {
    dagreGraph.setEdge(edge.source, edge.target);
  });

  dagre.layout(dagreGraph);

  return {
    nodes: nodes.map((node) => {
      const nodeWithPosition = dagreGraph.node(node.id);
      return {
        ...node,
        position: {
          x: nodeWithPosition.x - 125,
          y: nodeWithPosition.y - 60,
        },
      };
    }),
    edges,
  };
}

export default function DialogueCanvas({ dialogue }: DialogueCanvasProps) {
    const [nodes, setNodes, onNodesChange] = useNodesState<Node<DialogueNodeData>>([]);
    const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);

  useEffect(() => {
    // Convert dialogue structure to React Flow format
    // Node<DialogueNodeData> means a React Flow node with your custom data
    const flowNodes: Node<DialogueNodeData>[] = dialogue.nodes.map((node) => ({
      id: node.id,
      type: 'dialogue',
      data: {
        speaker: node.speaker,
        text: node.text,
        emotion: node.emotion,
      },
      position: { x: 0, y: 0 },
    }));

    const flowEdges: Edge[] = [];
    
    // Create edges from NPC nodes to player responses
    dialogue.nodes.forEach((node) => {
      if (node.responses) {
        node.responses.forEach((response, index) => {
          // Create node for the player response
          const playerNodeId = `${node.id}__choice_${index}`;
          flowNodes.push({
            id: playerNodeId,                                                              
            type: 'dialogue',                                             
            data: {                                                                        
              speaker: 'player',
              text: response.text,                                                         
              emotion: response.tone,  // repurposes the emotion slot for tone
            },                                                                             
            position: { x: 0, y: 0 },  // dagre will overwrite
          });           
          
          flowEdges.push({
            id: `${node.id}->${playerNodeId}`,
            source: node.id,
            target: playerNodeId,
            type: 'smoothstep',
            animated: true,
            style: { stroke: '#9CA3AF', strokeWidth: 2 },
          });
          
          const targetNode = dialogue.nodes.find(n => n.id === response.nextNodeId);
          if (targetNode) {
            flowEdges.push({
              id: `${playerNodeId}->${response.nextNodeId}`,
              source: playerNodeId,
              target: response.nextNodeId,
              type: 'smoothstep',
              animated: true,
              style: { stroke: '#9CA3AF', strokeWidth: 2 },
            });
          }
        });
      }
    });

    // Apply automatic layout
    const { nodes: layoutedNodes, edges: layoutedEdges } = getLayoutedElements(
      flowNodes,
      flowEdges
    );

    setNodes(layoutedNodes);
    setEdges(layoutedEdges);
  }, [dialogue, setNodes, setEdges]);

  return (
    <div style={{ height: '700px' }} className="border-2 border-gray-200 rounded-lg bg-white">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: 0.2 }}
        minZoom={0.1}
        maxZoom={1.5}
      >
        <Background 
          variant={BackgroundVariant.Dots} 
          gap={16} 
          size={1}
          color="#E5E7EB"
        />
        <Controls className="bg-white border border-gray-300 rounded-md" />
        <MiniMap 
          nodeColor={(node) => {
            if (node.type === 'dialogue') {
              return node.data.speaker === 'npc' ? '#DBEAFE' : '#D1FAE5';
            }
            return '#E5E7EB';
          }}
          className="bg-white border border-gray-300 rounded-md"
        />
      </ReactFlow>
    </div>
  );
}