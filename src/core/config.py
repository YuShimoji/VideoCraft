"""
Configuration management for AutoVideoCraft.

This module provides a centralized configuration system for the application,
allowing settings to be loaded from multiple sources and accessed throughout the application.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime


class Config:
    """Configuration manager for AutoVideoCraft.
    
    This class handles loading, validating, and accessing configuration settings
    from various sources including defaults, configuration files, and environment variables.
    """
    
    # Default configuration values
    DEFAULTS = {
        'project': {
            'name': 'AutoVideoCraft Project',
            'version': '1.0.0',
            'author': 'AutoVideoCraft',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        'audio': {
            'enabled': True,
            'engine': 'gtts',  # 'gtts', 'voicevox', 'polly', etc.
            'lang': 'ja',
            'slow': False,
            'output_dir': 'output/audio',
            'voice': 'default',
            'speed': 1.0,
            'pitch': 0,
            'volume': 1.0
        },
        'video': {
            'enabled': True,
            'width': 1280,
            'height': 720,
            'fps': 24,
            'bg_color': '#1a1a2e',
            'bg_image': None,
            'font': 'Meiryo',
            'font_size': 48,
            'font_color': '#ffffff',
            'text_position': 'center',
            'text_align': 'center',
            'output_dir': 'output/videos',
            'format': 'mp4',
            'codec': 'libx264',
            'audio_codec': 'aac',
            'bitrate': None,
            'audio_bitrate': '192k'
        },
        'subtitle': {
            'enabled': True,
            'font': 'Meiryo',
            'font_size': 36,
            'color': '#ffffff',
            'bg_color': 'rgba(0, 0, 0, 0.5)',
            'outline_color': '#000000',
            'outline_width': 2,
            'position': 'bottom',
            'margin': 50,
            'align': 'center'
        },
        'effects': {
            'fade_in': 0.5,  # seconds
            'fade_out': 0.5,  # seconds
            'transition': 'fade',  # 'fade', 'slide', 'wipe', 'cut', etc.
            'transition_duration': 0.5  # seconds
        },
        'advanced': {
            'temp_dir': 'temp',
            'keep_temp_files': False,
            'log_level': 'INFO',  # 'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'
            'max_workers': 4,
            'timeout': 300  # seconds
        }
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize the configuration manager.
        
        Args:
            config_path: Optional path to a JSON configuration file.
        """
        self._config = self._load_config(config_path)
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load configuration from file and merge with defaults.
        
        Args:
            config_path: Path to the configuration file.
            
        Returns:
            Merged configuration dictionary.
        """
        # Start with a deep copy of defaults
        import copy
        config = copy.deepcopy(self.DEFAULTS)
        
        # Load from file if provided
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                    # Recursively merge with defaults
                    self._merge_dicts(config, file_config)
                
                # Update the last modified time
                if 'project' not in config:
                    config['project'] = {}
                config['project']['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
            except Exception as e:
                raise ValueError(f"Failed to load configuration from {config_path}: {e}")
        
        return config
    
    @staticmethod
    def _merge_dicts(dest: Dict, source: Dict) -> Dict:
        """Recursively merge two dictionaries.
        
        Args:
            dest: Destination dictionary to merge into.
            source: Source dictionary to merge from.
            
        Returns:
            The merged dictionary.
        """
        for key, value in source.items():
            if key in dest and isinstance(dest[key], dict) and isinstance(value, dict):
                # Recurse into sub-dictionaries
                Config._merge_dicts(dest[key], value)
            else:
                # Overwrite with source value
                dest[key] = value
        return dest
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by dot notation key.
        
        Args:
            key: Dot-notation key (e.g., 'video.width').
            default: Default value if key is not found.
            
        Returns:
            The configuration value or default if not found.
        """
        keys = key.split('.')
        value = self._config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def to_dict(self) -> Dict[str, Any]:
        """Get the entire configuration as a dictionary.
        
        Returns:
            The complete configuration dictionary.
        """
        return self._config
    
    def update(self, updates: Dict[str, Any]) -> None:
        """Update configuration with new values.
        
        Args:
            updates: Dictionary of updates to apply.
        """
        self._merge_dicts(self._config, updates)
    
    def save(self, path: str) -> None:
        """Save the current configuration to a file.
        
        Args:
            path: Path to save the configuration file.
        """
        # Ensure the directory exists
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)
