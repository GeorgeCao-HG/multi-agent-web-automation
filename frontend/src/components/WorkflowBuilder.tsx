import React, { useCallback, useState } from 'react';
import ReactFlow, {
  Node,
  Edge,
  addEdge,
  Connection,
  useNodesState,
  useEdgesState,
  Controls,
  Background,
  MiniMap,
} from 'reactflow';
import 'reactflow/dist/style.css';

import { Box, Paper } from '@mui/material';
import NodePanel from './NodePanel';
import CustomAgentNode from './nodes/CustomAgentNode';
import CustomMessageNode from './nodes/CustomMessageNode';
import CustomTaskNode from './nodes/CustomTaskNode';
import ExecutionPanel from './ExecutionPanel';

const nodeTypes = {
  agentNode: CustomAgentNode,
  messageNode: CustomMessageNode,
  taskNode: CustomTaskNode,
};

const initialNodes: Node[] = [
  {
    id: '1',
    type: 'agentNode',
    position: { x: 100, y: 100 },
    data: { 
      label: 'Agent 1: Relevant Elements',
      agentType: 'element_selector',
      config: {
        model: 'gpt-4o-mini',
        description: 'Extract TOP 10 interactive elements most relevant to user goals from web pages'
      }
    },
  },
  {
    id: '2',
    type: 'agentNode',
    position: { x: 400, y: 100 },
    data: { 
      label: 'Agent 2: Select Action',
      agentType: 'action_selector',
      config: {
        model: 'gpt-4o-mini',
        description: 'Determine the most appropriate action based on selected elements'
      }
    },
  },
  {
    id: '3',
    type: 'agentNode',
    position: { x: 700, y: 100 },
    data: { 
      label: 'Agent 3: Regulate Action',
      agentType: 'action_formatter',
      config: {
        model: 'gpt-4o-mini',
        description: 'Format actions into executable structured format'
      }
    },
  },
  {
    id: '4',
    type: 'agentNode',
    position: { x: 1000, y: 100 },
    data: { 
      label: 'Agent 4: Monitor',
      agentType: 'monitor',
      config: {
        model: 'gpt-4o-mini',
        description: 'Monitor execution process and handle errors'
      }
    },
  },
];

const initialEdges: Edge[] = [
  { id: 'e1-2', source: '1', target: '2', animated: true },
  { id: 'e2-3', source: '2', target: '3', animated: true },
  { id: 'e3-4', source: '3', target: '4', animated: true },
];

const WorkflowBuilder: React.FC = () => {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
  const [isExecuting, setIsExecuting] = useState(false);
  const [executionLogs, setExecutionLogs] = useState<string[]>([]);

  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  const addNode = useCallback(
    (nodeType: string) => {
      const newNode: Node = {
        id: `${nodes.length + 1}`,
        type: nodeType,
        position: { x: Math.random() * 400, y: Math.random() * 400 },
        data: { 
          label: `New ${nodeType}`,
          ...(nodeType === 'agentNode' && {
            agentType: 'custom',
            config: {
              model: 'gpt-4o-mini',
              description: 'Custom agent'
            }
          }),
          ...(nodeType === 'taskNode' && {
            url: '',
            goal: '',
            payload: {}
          })
        },
      };
      setNodes((nds) => nds.concat(newNode));
    },
    [nodes.length, setNodes]
  );

  const executeWorkflow = async () => {
    setIsExecuting(true);
    setExecutionLogs(['Starting workflow execution...']);
    
    try {
      const response = await fetch('/api/execute', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          nodes,
          edges,
        }),
      });
      
      if (response.ok) {
        const reader = response.body?.getReader();
        if (reader) {
          while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            
            const text = new TextDecoder().decode(value);
            const lines = text.split('\n').filter(line => line.trim());
            
            for (const line of lines) {
              if (line.startsWith('data: ')) {
                try {
                  const data = JSON.parse(line.slice(6));
                  setExecutionLogs(prev => [...prev, data.message]);
                } catch (e) {
                  console.error('Failed to parse log:', e);
                }
              }
            }
          }
        }
      }
    } catch (error) {
      console.error('Failed to execute workflow:', error);
      setExecutionLogs(prev => [...prev, `Error: ${error}`]);
    } finally {
      setIsExecuting(false);
    }
  };

  const stopExecution = () => {
    setIsExecuting(false);
    setExecutionLogs(prev => [...prev, 'Workflow execution stopped']);
  };

  return (
    <Box sx={{ height: '100vh', display: 'flex' }}>
      <Box sx={{ flex: 1, position: 'relative' }}>
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          nodeTypes={nodeTypes}
          fitView
        >
          <Controls />
          <MiniMap />
          <Background variant="dots" gap={12} size={1} />
        </ReactFlow>
        
        <NodePanel onAddNode={addNode} />
      </Box>
      
      <Paper sx={{ width: 350, p: 2, overflow: 'auto' }}>
        <ExecutionPanel
          isExecuting={isExecuting}
          logs={executionLogs}
          onExecute={executeWorkflow}
          onStop={stopExecution}
        />
      </Paper>
    </Box>
  );
};

export default WorkflowBuilder;