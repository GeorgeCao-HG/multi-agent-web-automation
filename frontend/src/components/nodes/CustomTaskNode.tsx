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
import { Settings, Task, PlayArrow } from '@mui/icons-material';

interface TaskNodeData {
  label: string;
  url: string;
  goal: string;
  taskType?: string;
  payload?: any;
}

const CustomTaskNode: React.FC<NodeProps<TaskNodeData>> = ({ data, id }) => {
  const [open, setOpen] = useState(false);
  const [taskData, setTaskData] = useState({
    url: data.url || '',
    goal: data.goal || '',
    taskType: data.taskType || 'navigation',
  });

  const taskTypes = [
    { value: 'navigation', label: 'Navigation Task' },
    { value: 'data_extraction', label: 'Data Extraction' },
    { value: 'form_filling', label: 'Form Filling' },
    { value: 'interaction', label: 'Page Interaction' },
  ];

  const handleSave = () => {
    data.url = taskData.url;
    data.goal = taskData.goal;
    data.taskType = taskData.taskType;
    setOpen(false);
  };

  const executeTask = () => {
    console.log('Execute task:', data);
    // Can trigger individual execution of this task here
  };

  return (
    <>
      <Paper
        sx={{
          p: 2,
          minWidth: 220,
          border: '2px solid #2196F3',
          borderRadius: 2,
          backgroundColor: '#f7faff',
          position: 'relative',
        }}
      >
        <Handle
          type="target"
          position={Position.Left}
          style={{ background: '#2196F3' }}
        />
        
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Task color="primary" />
            <Typography variant="subtitle2" sx={{ fontWeight: 'bold' }}>
              {data.label}
            </Typography>
          </Box>
          <Box>
            <IconButton size="small" onClick={executeTask} color="primary">
              <PlayArrow fontSize="small" />
            </IconButton>
            <IconButton size="small" onClick={() => setOpen(true)}>
              <Settings fontSize="small" />
            </IconButton>
          </Box>
        </Box>
        
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          {taskTypes.find(t => t.value === data.taskType)?.label || 'Task Node'}
        </Typography>
        
        {data.url && (
          <Typography variant="caption" sx={{ 
            display: 'block', 
            mt: 1,
            color: 'primary.main',
            maxWidth: 200,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap'
          }}>
            URL: {data.url}
          </Typography>
        )}
        
        {data.goal && (
          <Typography variant="caption" sx={{ 
            display: 'block', 
            mt: 0.5,
            maxWidth: 200,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap'
          }}>
            Goal: {data.goal}
          </Typography>
        )}

        <Handle
          type="source"
          position={Position.Right}
          style={{ background: '#2196F3' }}
        />
      </Paper>

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>Configure Task Node</DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
            <TextField
              label="Task Label"
              value={data.label}
              onChange={(e) => (data.label = e.target.value)}
              fullWidth
            />
            
            <FormControl fullWidth>
              <InputLabel>Task Type</InputLabel>
              <Select
                value={taskData.taskType}
                label="Task Type"
                onChange={(e) => setTaskData({ ...taskData, taskType: e.target.value })}
              >
                {taskTypes.map((type) => (
                  <MenuItem key={type.value} value={type.value}>
                    {type.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            <TextField
              label="Target URL"
              value={taskData.url}
              onChange={(e) => setTaskData({ ...taskData, url: e.target.value })}
              fullWidth
              placeholder="https://example.com"
            />

            <TextField
              label="Task Goal"
              value={taskData.goal}
              onChange={(e) => setTaskData({ ...taskData, goal: e.target.value })}
              multiline
              rows={3}
              fullWidth
              placeholder="Describe the task you want to complete..."
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpen(false)}>Cancel</Button>
          <Button onClick={handleSave} variant="contained">Save</Button>
        </DialogActions>
      </Dialog>
    </>
  );
};

export default memo(CustomTaskNode);