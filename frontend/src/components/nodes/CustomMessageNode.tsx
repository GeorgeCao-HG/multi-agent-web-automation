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
} from '@mui/material';
import { Settings, Message } from '@mui/icons-material';

interface MessageNodeData {
  label: string;
  message?: string;
  isSystemMessage?: boolean;
}

const CustomMessageNode: React.FC<NodeProps<MessageNodeData>> = ({ data, id }) => {
  const [open, setOpen] = useState(false);
  const [message, setMessage] = useState(data.message || '');

  const handleSave = () => {
    data.message = message;
    setOpen(false);
  };

  return (
    <>
      <Paper
        sx={{
          p: 2,
          minWidth: 200,
          border: '2px solid #FFC107',
          borderRadius: 2,
          backgroundColor: '#fffdf7',
          position: 'relative',
        }}
      >
        <Handle
          type="target"
          position={Position.Left}
          style={{ background: '#FFC107' }}
        />
        
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Message color="warning" />
            <Typography variant="subtitle2" sx={{ fontWeight: 'bold' }}>
              {data.label}
            </Typography>
          </Box>
          <IconButton size="small" onClick={() => setOpen(true)}>
            <Settings fontSize="small" />
          </IconButton>
        </Box>
        
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          Message Node
        </Typography>
        
        {data.message && (
          <Typography variant="caption" sx={{ 
            display: 'block', 
            mt: 1, 
            maxWidth: 180,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap'
          }}>
            {data.message}
          </Typography>
        )}

        <Handle
          type="source"
          position={Position.Right}
          style={{ background: '#FFC107' }}
        />
      </Paper>

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Configure Message Node</DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
            <TextField
              label="Node Label"
              value={data.label}
              onChange={(e) => (data.label = e.target.value)}
              fullWidth
            />
            
            <TextField
              label="Message Content"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              multiline
              rows={4}
              fullWidth
              placeholder="Enter the message content to display..."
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

export default memo(CustomMessageNode);