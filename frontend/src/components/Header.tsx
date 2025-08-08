import React from 'react';
import { AppBar, Toolbar, Typography, Button, Box } from '@mui/material';
import { PlayArrow, Save, Stop } from '@mui/icons-material';
import VisionStatusIndicator from './VisionStatusIndicator';

interface HeaderProps {
  onExecute?: () => void;
  onSave?: () => void;
  onStop?: () => void;
  isExecuting?: boolean;
}

const Header: React.FC<HeaderProps> = ({ 
  onExecute, 
  onSave, 
  onStop, 
  isExecuting = false 
}) => {
  return (
    <AppBar position="static">
      <Toolbar>
        <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
          Multi-Agent Web Automation System
        </Typography>
        
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
          <VisionStatusIndicator />
        </Box>
        
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Button
            color="inherit"
            startIcon={<Save />}
            onClick={onSave}
          >
            Save Workflow
          </Button>
          {!isExecuting ? (
            <Button
              color="inherit"
              startIcon={<PlayArrow />}
              onClick={onExecute}
              variant="outlined"
            >
              Execute Workflow
            </Button>
          ) : (
            <Button
              color="inherit"
              startIcon={<Stop />}
              onClick={onStop}
              variant="outlined"
            >
              Stop Execution
            </Button>
          )}
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default Header;