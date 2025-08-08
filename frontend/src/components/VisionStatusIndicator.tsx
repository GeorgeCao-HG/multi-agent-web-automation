import React, { useState, useEffect } from 'react';
import { 
  Chip, 
  Tooltip, 
  Box,
  Typography,
  Alert
} from '@mui/material';
import { 
  Visibility, 
  VisibilityOff, 
  Computer,
  CheckCircle,
  Error
} from '@mui/icons-material';

interface VisionStatus {
  available: boolean;
  opencv_installed: boolean;
  tesseract_available: boolean;
  easyocr_available: boolean;
  performance_level: 'high' | 'medium' | 'low' | 'disabled';
}

const VisionStatusIndicator: React.FC = () => {
  const [visionStatus, setVisionStatus] = useState<VisionStatus>({
    available: false,
    opencv_installed: false,
    tesseract_available: false,
    easyocr_available: false,
    performance_level: 'disabled'
  });
  const [loading, setLoading] = useState(true);
  const [showDetails, setShowDetails] = useState(false);

  useEffect(() => {
    checkVisionCapabilities();
  }, []);

  const checkVisionCapabilities = async () => {
    try {
      const response = await fetch('/api/vision/status');
      if (response.ok) {
        const status = await response.json();
        setVisionStatus(status);
      } else {
        // Simulate status (when API is unavailable)
        setVisionStatus({
          available: true,
          opencv_installed: true,
          tesseract_available: false,
          easyocr_available: true,
          performance_level: 'medium'
        });
      }
    } catch (error) {
      console.warn('Unable to check computer vision status:', error);
      // Set default status
      setVisionStatus({
        available: false,
        opencv_installed: false,
        tesseract_available: false,
        easyocr_available: false,
        performance_level: 'disabled'
      });
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = () => {
    if (!visionStatus.available) return 'error';
    switch (visionStatus.performance_level) {
      case 'high': return 'success';
      case 'medium': return 'warning';
      case 'low': return 'info';
      default: return 'error';
    }
  };

  const getStatusIcon = () => {
    if (!visionStatus.available) return <VisibilityOff />;
    switch (visionStatus.performance_level) {
      case 'high': return <CheckCircle />;
      case 'medium': return <Computer />;
      case 'low': return <Visibility />;
      default: return <Error />;
    }
  };

  const getStatusText = () => {
    if (!visionStatus.available) return 'Computer Vision Unavailable';
    switch (visionStatus.performance_level) {
      case 'high': return 'Computer Vision - High Performance';
      case 'medium': return 'Computer Vision - Medium Performance';
      case 'low': return 'Computer Vision - Basic Features';
      default: return 'Computer Vision Disabled';
    }
  };

  const getTooltipContent = () => {
    return (
      <Box sx={{ maxWidth: 300 }}>
        <Typography variant="subtitle2" sx={{ mb: 1 }}>
          Computer Vision Status
        </Typography>
        
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 0.5 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            {visionStatus.opencv_installed ? <CheckCircle color="success" fontSize="small" /> : <Error color="error" fontSize="small" />}
            <Typography variant="body2">
              OpenCV: {visionStatus.opencv_installed ? 'Installed' : 'Not Installed'}
            </Typography>
          </Box>
          
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            {visionStatus.tesseract_available ? <CheckCircle color="success" fontSize="small" /> : <Error color="error" fontSize="small" />}
            <Typography variant="body2">
              Tesseract OCR: {visionStatus.tesseract_available ? 'Available' : 'Unavailable'}
            </Typography>
          </Box>
          
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            {visionStatus.easyocr_available ? <CheckCircle color="success" fontSize="small" /> : <Error color="error" fontSize="small" />}
            <Typography variant="body2">
              EasyOCR: {visionStatus.easyocr_available ? 'Available' : 'Unavailable'}
            </Typography>
          </Box>
        </Box>
        
        {!visionStatus.available && (
          <Typography variant="caption" sx={{ mt: 1, color: 'warning.main' }}>
            System will fallback to traditional DOM parsing mode
          </Typography>
        )}
      </Box>
    );
  };

  if (loading) {
    return (
      <Chip
        icon={<Computer />}
        label="Checking..."
        size="small"
        variant="outlined"
      />
    );
  }

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
      <Tooltip title={getTooltipContent()}>
        <Chip
          icon={getStatusIcon()}
          label={getStatusText()}
          color={getStatusColor() as any}
          size="small"
          variant={visionStatus.available ? "filled" : "outlined"}
          onClick={() => setShowDetails(!showDetails)}
          sx={{ cursor: 'pointer' }}
        />
      </Tooltip>
      
      {showDetails && (
        <Alert 
          severity={visionStatus.available ? "info" : "warning"}
          sx={{ fontSize: '0.75rem' }}
        >
          <Typography variant="caption">
            {visionStatus.available ? (
              `Computer vision functionality is available. Recommend using "Hybrid Element Selector" for optimal performance.`
            ) : (
              'Computer vision functionality is unavailable. Please install dependencies like OpenCV to enable advanced features.'
            )}
          </Typography>
        </Alert>
      )}
    </Box>
  );
};

export default VisionStatusIndicator;