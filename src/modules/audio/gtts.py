"""
gTTS (Google Text-to-Speech) implementation for AutoVideoCraft.

This module provides a gTTS-based implementation of the AudioGenerator interface,
allowing text-to-speech conversion using Google's TTS service.
"""

import os
import tempfile
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

from gtts import gTTS
from core.logger import Logger


class GTTSGenerator:
    """gTTS-based implementation of the AudioGenerator interface."""
    
    def __init__(self, lang: str = 'ja', slow: bool = False, **kwargs):
        """Initialize the gTTS generator.
        
        Args:
            lang: Language code (e.g., 'en', 'ja').
            slow: Whether to speak slowly.
            **kwargs: Additional configuration options.
        """
        self.lang = lang
        self.slow = slow
        self.logger = Logger.get_instance(__name__)
        
        # Default configuration
        self.config = {
            'format': 'mp3',  # Default output format
            'output_dir': 'output/audio',  # Default output directory
        }
        
        # Update with any provided configuration
        self.config.update(kwargs)
        
        # Create output directory if it doesn't exist
        os.makedirs(self.config['output_dir'], exist_ok=True)
    
    def generate_audio(self, text: str, output_path: Optional[str] = None, **kwargs) -> Optional[str]:
        """Generate audio from text using gTTS.
        
        Args:
            text: The text to convert to speech.
            output_path: Path to save the generated audio file. If None, a temporary file is created.
            **kwargs: Additional arguments to pass to gTTS.
            
        Returns:
            Path to the generated audio file, or None if generation failed.
        """
        try:
            # Use provided output path or create a temporary file
            if output_path is None:
                _, ext = os.path.splitext(self.config['format'])
                if not ext:
                    ext = '.mp3'
                output_file = tempfile.NamedTemporaryFile(
                    suffix=ext,
                    dir=self.config['output_dir'],
                    delete=False
                )
                output_path = output_file.name
                output_file.close()
            
            # Generate speech using gTTS
            tts = gTTS(text=text, lang=self.lang, slow=self.slow, **kwargs)
            tts.save(output_path)
            
            self.logger.info(f"Generated audio: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Failed to generate audio: {e}")
            return None

    def _probe_duration(self, path: str) -> float:
        """Probe audio duration in seconds using ffprobe.
        Returns 0.0 if probing fails.
        """
        try:
            cmd = [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=nokey=1:noprint_wrappers=1',
                path
            ]
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if result.returncode != 0:
                self.logger.debug(f"ffprobe failed for {path}: {result.stderr}")
                return 0.0
            return float(result.stdout.strip()) if result.stdout.strip() else 0.0
        except Exception as e:
            self.logger.debug(f"Duration probe error for {path}: {e}")
            return 0.0

    def generate(self, text: str, output_path: str, **kwargs) -> Tuple[bool, float]:
        """Generate audio and ensure it is saved to output_path.

        Returns:
            (success: bool, duration: float)
        """
        try:
            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)

            # Determine desired extension
            desired_ext = os.path.splitext(output_path)[1].lower().lstrip('.') or self.config.get('format', 'mp3')

            # Generate as MP3 first (native gTTS output)
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.mp3', dir=self.config['output_dir'], delete=False) as tmpf:
                temp_mp3 = tmpf.name

            gen_path = self.generate_audio(text, temp_mp3, **kwargs)
            if not gen_path or not os.path.exists(gen_path):
                return False, 0.0

            # If desired format is mp3, move/copy to output; else convert
            if desired_ext == 'mp3' or output_path.lower().endswith('.mp3'):
                try:
                    # Overwrite safely
                    if os.path.abspath(gen_path) != os.path.abspath(output_path):
                        # Use ffmpeg to remux to ensure consistency
                        cmd = ['ffmpeg', '-y', '-i', gen_path, output_path]
                        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                    success = True
                finally:
                    try:
                        os.unlink(gen_path)
                    except Exception:
                        pass
            else:
                success = self.convert_audio_format(gen_path, output_path)
                try:
                    os.unlink(gen_path)
                except Exception:
                    pass

            duration = self._probe_duration(output_path) if success else 0.0
            return success, duration
        except Exception as e:
            self.logger.error(f"Failed to generate output audio: {e}")
            return False, 0.0
    
    def get_available_voices(self) -> List[Dict[str, str]]:
        """Get a list of available voices for gTTS.
        
        Note: gTTS doesn't provide a direct way to list available voices,
        so we return a list of common languages.
        
        Returns:
            A list of dictionaries containing voice information.
        """
        # Common languages supported by gTTS
        common_languages = [
            {'id': 'en', 'name': 'English', 'gender': 'unspecified'},
            {'id': 'ja', 'name': 'Japanese', 'gender': 'unspecified'},
            {'id': 'es', 'name': 'Spanish', 'gender': 'unspecified'},
            {'id': 'fr', 'name': 'French', 'gender': 'unspecified'},
            {'id': 'de', 'name': 'German', 'gender': 'unspecified'},
            {'id': 'it', 'name': 'Italian', 'gender': 'unspecified'},
            {'id': 'pt', 'name': 'Portuguese', 'gender': 'unspecified'},
            {'id': 'ru', 'name': 'Russian', 'gender': 'unspecified'},
            {'id': 'zh-CN', 'name': 'Chinese (Simplified)', 'gender': 'unspecified'},
            {'id': 'zh-TW', 'name': 'Chinese (Traditional)', 'gender': 'unspecified'},
        ]
        
        return common_languages
    
    def set_voice(self, voice_id: str) -> bool:
        """Set the voice to use for speech synthesis.
        
        Args:
            voice_id: The ID of the voice to use.
            
        Returns:
            True if the voice was set successfully, False otherwise.
        """
        # gTTS doesn't support selecting specific voices, only languages
        self.lang = voice_id
        return True
    
    def get_supported_formats(self) -> List[str]:
        """Get a list of supported audio formats.
        
        Returns:
            A list of supported audio formats (file extensions).
        """
        return ['mp3', 'wav', 'ogg']
    
    def convert_audio_format(self, input_path: str, output_path: str) -> bool:
        """Convert an audio file to a different format using ffmpeg.
        
        Args:
            input_path: Path to the input audio file.
            output_path: Path to save the converted audio file.
            
        Returns:
            True if conversion was successful, False otherwise.
        """
        try:
            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Use ffmpeg to convert the audio format
            cmd = [
                'ffmpeg',
                '-i', input_path,  # Input file
                '-y',  # Overwrite output file if it exists
                output_path  # Output file
            ]
            
            # Run the command
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            if result.returncode != 0:
                self.logger.error(f"Failed to convert audio: {result.stderr}")
                return False
                
            self.logger.info(f"Converted audio: {input_path} -> {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error converting audio: {e}")
            return False
