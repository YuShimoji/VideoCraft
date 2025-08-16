"""
Base audio processing module for AutoVideoCraft.

This module defines the abstract base class for all audio processing implementations,
ensuring a consistent interface for different audio backends.
"""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

from core.logger import Logger


class AudioGenerator(ABC):
    """Abstract base class for audio generation.
    
    This class defines the interface that all audio generation implementations
    must follow to be compatible with AutoVideoCraft.
    """
    
    def __init__(self, **kwargs):
        """Initialize the audio generator with configuration.
        
        Args:
            **kwargs: Configuration options specific to the implementation.
        """
        self.config = kwargs
        self.logger = Logger.get_instance(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    def generate(self, text: str, output_path: Union[str, Path]) -> Tuple[bool, float]:
        """Generate speech from text and save to a file.
        
        Args:
            text: The text to convert to speech.
            output_path: Path to save the generated audio file.
            
        Returns:
            A tuple of (success, duration) where success is a boolean indicating
            whether the operation was successful, and duration is the length of
            the generated audio in seconds.
        """
        pass
    
    @abstractmethod
    def get_available_voices(self) -> List[Dict[str, str]]:
        """Get a list of available voices for this generator.
        
        Returns:
            A list of dictionaries containing voice information, with at least
            'id' and 'name' keys for each voice.
        """
        pass
    
    def get_voice_name(self, voice_id: str) -> str:
        """Get the display name for a voice ID.
        
        Args:
            voice_id: The ID of the voice.
            
        Returns:
            The display name of the voice, or the ID if not found.
        """
        for voice in self.get_available_voices():
            if voice['id'] == voice_id:
                return voice.get('name', voice_id)
        return voice_id
    
    def get_supported_formats(self) -> List[str]:
        """Get a list of supported audio file formats.
        
        Returns:
            A list of supported file extensions (e.g., ['mp3', 'wav']).
        """
        return ['mp3', 'wav', 'ogg']
    
    def validate_output_path(self, path: Union[str, Path]) -> bool:
        """Validate that the output path has a supported file extension.
        
        Args:
            path: The output file path to validate.
            
        Returns:
            True if the path has a supported extension, False otherwise.
        """
        path = Path(path)
        return path.suffix.lower().lstrip('.') in self.get_supported_formats()
    
    def set_voice(self, voice_id: str) -> bool:
        """Set the voice to use for speech generation.
        
        Args:
            voice_id: The ID of the voice to use.
            
        Returns:
            True if the voice was set successfully, False otherwise.
        """
        if not any(v['id'] == voice_id for v in self.get_available_voices()):
            self.logger.warning(f"Voice '{voice_id}' not found")
            return False
        
        self.config['voice'] = voice_id
        return True
    
    def set_language(self, lang_code: str) -> None:
        """Set the language for speech generation.
        
        Args:
            lang_code: ISO 639-1 language code (e.g., 'en', 'ja').
        """
        self.config['lang'] = lang_code
    
    def set_speed(self, speed: float) -> None:
        """Set the speech rate.
        
        Args:
            speed: Speech rate multiplier (e.g., 1.0 = normal, 0.5 = slower, 2.0 = faster).
        """
        self.config['speed'] = max(0.1, min(5.0, speed))  # Clamp between 0.1 and 5.0
    
    def set_pitch(self, pitch: float) -> None:
        """Set the speech pitch.
        
        Args:
            pitch: Pitch adjustment (implementation-dependent, typically 0.5 to 2.0).
        """
        self.config['pitch'] = max(0.1, min(3.0, pitch))  # Clamp between 0.1 and 3.0
    
    def set_volume(self, volume: float) -> None:
        """Set the output volume.
        
        Args:
            volume: Volume level (0.0 to 1.0).
        """
        self.config['volume'] = max(0.0, min(1.0, volume))  # Clamp between 0.0 and 1.0
