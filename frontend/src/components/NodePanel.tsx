import React from 'react';
import { 
  Paper, 
  Typography, 
  Button, 
  Box, 
  Select, 
  MenuItem, 
  FormControl,
  InputLabel
} from '@mui/material';
import { Add } from '@mui/icons-material';

interface NodePanelProps {
  onAddNode: (nodeType: string) => void;
}

const NodePanel: React.FC<NodePanelProps> = ({ onAddNode }) => {
  const [selectedNodeType, setSelectedNodeType] = React.useState('agentNode');

  const nodeTypes = [
    { value: 'agentNode', label: 'Agent Node' },
    { value: 'messageNode', label: 'Message Node' },
    { value: 'taskNode', label: 'Task Node' },
  ];

  return (
    <Paper
      sx={{
        position: 'absolute',
        top: 10,
        left: 10,
        zIndex: 1000,
        p: 2,
        minWidth: 200,
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        backdropFilter: 'blur(8px)',
      }}
    >
      <Typography variant="h6" gutterBottom>
        Add Node
      </Typography>
      
      <Box sx={{ mb: 2 }}>
        <FormControl fullWidth size="small">
          <InputLabel>Node Type</InputLabel>
          <Select
            value={selectedNodeType}
            label="Node Type"
            onChange={(e) => setSelectedNodeType(e.target.value)}
          >
            {nodeTypes.map((type) => (
              <MenuItem key={type.value} value={type.value}>
                {type.label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>
      </Box>
      
      <Button
        variant="contained"
        startIcon={<Add />}
        fullWidth
        onClick={() => onAddNode(selectedNodeType)}
      >
        Add Node
      </Button>
      
      <Box sx={{ mt: 2 }}>
        <Typography variant="body2" color="text.secondary">
          Drag nodes to canvas, connect nodes with mouse to build workflow
        </Typography>
      </Box>
    </Paper>
  );
};

export default NodePanel;