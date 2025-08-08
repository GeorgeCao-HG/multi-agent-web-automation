import React, { memo, useState } from 'react';
import { Handle, Position, NodeProps } from 'reactflow';
import {
  Paper,
  Typography,
  Box,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
} from '@mui/material';
import { Settings, SmartToy } from '@mui/icons-material';

interface AgentNodeData {
  label: string;
  agentType: string;
  config: {
    model: string;
    description: string;
  };
}

const CustomAgentNode: React.FC<NodeProps<AgentNodeData>> = ({ data, id }) => {
  const [open, setOpen] = useState(false);
  const [config, setConfig] = useState(data.config);

  const agentTypes = [
    { value: 'element_selector', label: 'Element Selector' },
    { value: 'hybrid_element_selector', label: 'Hybrid Element Selector ⭐' },
    { value: 'vision_agent', label: 'Computer Vision Agent ⭐' },
    { value: 'action_selector', label: 'Action Selector' },
    { value: 'action_formatter', label: 'Action Formatter' },
    { value: 'monitor', label: 'Monitor' },
    { value: 'custom', label: 'Custom' },
  ];

  const models = [
    { value: 'gpt-4o-mini', label: 'GPT-4O Mini' },
    { value: 'gpt-4', label: 'GPT-4' },
    { value: 'gpt-3.5-turbo', label: 'GPT-3.5 Turbo' },
  ];

  const handleSave = () => {
    // Update node data
    data.config = config;
    setOpen(false);
  };

  return (
    <>
      <Paper
        sx={{
          p: 2,
          minWidth: 200,
          border: '2px solid #4CAF50',
          borderRadius: 2,
          backgroundColor: '#f8fff8',
          position: 'relative',
        }}
      >
        <Handle
          type="target"
          position={Position.Left}
          style={{ background: '#4CAF50' }}
        />
        
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <SmartToy color="success" />
            <Typography variant="subtitle2" sx={{ fontWeight: 'bold' }}>
              {data.label}
            </Typography>
          </Box>
          <IconButton size="small" onClick={() => setOpen(true)}>
            <Settings fontSize="small" />
          </IconButton>
        </Box>
        
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          {agentTypes.find(t => t.value === data.agentType)?.label || data.agentType}
        </Typography>
        
        <Typography variant="caption" sx={{ display: 'block', mt: 1 }}>
          Model: {config.model}
        </Typography>

        <Handle
          type="source"
          position={Position.Right}
          style={{ background: '#4CAF50' }}
        />
      </Paper>

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Configure Agent</DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
            <TextField
              label="Node Label"
              value={data.label}
              onChange={(e) => (data.label = e.target.value)}
              fullWidth
            />
            
            <FormControl fullWidth>
              <InputLabel>Agent Type</InputLabel>
              <Select
                value={data.agentType}
                label="Agent Type"
                onChange={(e) => (data.agentType = e.target.value)}
              >
                {agentTypes.map((type) => (
                  <MenuItem key={type.value} value={type.value}>
                    {type.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            <FormControl fullWidth>
              <InputLabel>Model</InputLabel>
              <Select
                value={config.model}
                label="Model"
                onChange={(e) => setConfig({ ...config, model: e.target.value })}
              >
                {models.map((model) => (
                  <MenuItem key={model.value} value={model.value}>
                    {model.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            <TextField
              label="Description"
              value={config.description}
              onChange={(e) => setConfig({ ...config, description: e.target.value })}
              multiline
              rows={3}
              fullWidth
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpen(false)}>取消</Button>
          <Button onClick={handleSave} variant="contained">保存</Button>
        </DialogActions>
      </Dialog>
    </>
  );
};

export default memo(CustomAgentNode);