"""
Logging configuration for AutoVideoCraft.

This module provides a centralized logging system for the application,
with support for both console and file output with configurable log levels.
"""
import logging
import os
from typing import Optional, Dict, Any
from pathlib import Path


class Logger:
    """Logger configuration and management for AutoVideoCraft.
    
    This class handles the setup and configuration of the application's logging system.
    It provides a consistent way to log messages with different severity levels.
    """
    
    # Default log format
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Default log file path
    DEFAULT_LOG_FILE = 'autovideocraft.log'
    
    # Log level mapping
    LOG_LEVELS = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL
    }
    
    _instance = None
    
    def __new__(cls, name: Optional[str] = None, log_level: str = 'INFO', 
                log_file: Optional[str] = None):
        """Create a singleton instance of the logger.
        
        Args:
            name: Logger name (usually __name__ of the calling module).
            log_level: Minimum log level to display.
            log_file: Path to the log file. If None, uses the default.
        """
        if cls._instance is None:
            cls._instance = super(Logger, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, name: Optional[str] = None, log_level: str = 'INFO',
                 log_file: Optional[str] = None):
        """Initialize the logger.
        
        Args:
            name: Logger name (usually __name__ of the calling module).
            log_level: Minimum log level to display.
            log_file: Path to the log file. If None, uses the default.
        """
        if self._initialized:
            return
            
        self._initialized = True
        self.name = name or __name__
        self.log_level = log_level.upper()
        self.log_file = log_file or self.DEFAULT_LOG_FILE
        
        # Create logger
        self.logger = logging.getLogger(self.name)
        self.logger.setLevel(self.LOG_LEVELS.get(self.log_level, logging.INFO))
        
        # Clear any existing handlers
        self.logger.handlers = []
        
        # Create formatter
        formatter = logging.Formatter(self.LOG_FORMAT)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # Create file handler
        try:
            # Ensure the log directory exists
            log_dir = os.path.dirname(self.log_file)
            if log_dir:
                os.makedirs(log_dir, exist_ok=True)
                
            file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
        except Exception as e:
            print(f"Warning: Failed to create file logger: {e}")
    
    def get_logger(self) -> logging.Logger:
        """Get the configured logger instance.
        
        Returns:
            The configured logger.
        """
        return self.logger
    
    @classmethod
    def get_instance(cls, name: Optional[str] = None, **kwargs) -> logging.Logger:
        """Get a logger instance.
        
        Args:
            name: Logger name (usually __name__ of the calling module).
            **kwargs: Additional arguments to pass to the Logger constructor.
            
        Returns:
            The configured logger instance.
        """
        return cls(name, **kwargs).logger


# Module-level logger instance
_logger = Logger.get_instance(__name__)

# Convenience functions for module-level logging
def debug(msg: str, *args, **kwargs) -> None:
    """Log a debug message."""
    _logger.debug(msg, *args, **kwargs)

def info(msg: str, *args, **kwargs) -> None:
    """Log an info message."""
    _logger.info(msg, *args, **kwargs)

def warning(msg: str, *args, **kwargs) -> None:
    """Log a warning message."""
    _logger.warning(msg, *args, **kwargs)

def error(msg: str, *args, **kwargs) -> None:
    """Log an error message."""
    _logger.error(msg, *args, **kwargs)

def critical(msg: str, *args, **kwargs) -> None:
    """Log a critical message."""
    _logger.critical(msg, *args, **kwargs)

def exception(msg: str, *args, exc_info=True, **kwargs) -> None:
    """Log an exception with traceback."""
    _logger.exception(msg, *args, exc_info=exc_info, **kwargs)
