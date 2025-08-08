import React from 'react';
import {
  Box,
  Typography,
  Button,
  Paper,
  List,
  ListItem,
  ListItemText,
  Chip,
  CircularProgress,
} from '@mui/material';
import { PlayArrow, Stop, Clear } from '@mui/icons-material';

interface ExecutionPanelProps {
  isExecuting: boolean;
  logs: string[];
  onExecute: () => void;
  onStop: () => void;
}

const ExecutionPanel: React.FC<ExecutionPanelProps> = ({
  isExecuting,
  logs,
  onExecute,
  onStop,
}) => {
  const [clearedLogs, setClearedLogs] = React.useState(false);

  const clearLogs = () => {
    setClearedLogs(true);
    setTimeout(() => setClearedLogs(false), 100);
  };

  return (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <Typography variant="h6" gutterBottom>
        Execution Console
      </Typography>
      
      <Box sx={{ mb: 2, display: 'flex', gap: 1, flexWrap: 'wrap' }}>
        {!isExecuting ? (
          <Button
            variant="contained"
            startIcon={<PlayArrow />}
            onClick={onExecute}
            color="primary"
          >
            Execute Workflow
          </Button>
        ) : (
          <Button
            variant="contained"
            startIcon={<Stop />}
            onClick={onStop}
            color="error"
          >
            Stop Execution
          </Button>
        )}
        
        <Button
          variant="outlined"
          startIcon={<Clear />}
          onClick={clearLogs}
          size="small"
        >
          Clear Logs
        </Button>
      </Box>

      <Box sx={{ mb: 2 }}>
        <Chip
          label={isExecuting ? 'Running' : 'Ready'}
          color={isExecuting ? 'warning' : 'success'}
          icon={isExecuting ? <CircularProgress size={16} /> : undefined}
        />
      </Box>

      <Paper
        sx={{
          flex: 1,
          p: 1,
          backgroundColor: '#1e1e1e',
          color: '#fff',
          overflow: 'auto',
          fontFamily: 'monospace',
        }}
      >
        <Typography variant="subtitle2" sx={{ mb: 1, color: '#90caf9' }}>
          Execution Logs:
        </Typography>
        
        <List dense sx={{ py: 0 }}>
          {logs.map((log, index) => (
            <ListItem key={index} sx={{ py: 0, px: 1 }}>
              <ListItemText
                primary={
                  <Typography variant="body2" sx={{ color: '#fff', fontSize: '0.8rem' }}>
                    [{new Date().toLocaleTimeString()}] {log}
                  </Typography>
                }
              />
            </ListItem>
          ))}
          {logs.length === 0 && (
            <ListItem sx={{ py: 1 }}>
              <ListItemText
                primary={
                  <Typography variant="body2" sx={{ color: '#666', fontStyle: 'italic' }}>
                    No execution logs yet...
                  </Typography>
                }
              />
            </ListItem>
          )}
        </List>
      </Paper>
    </Box>
  );
};

export default ExecutionPanel;