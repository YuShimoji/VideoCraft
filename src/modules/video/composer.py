"""
Video composition module for AutoVideoCraft.

This module provides functionality for composing videos with text, images, and audio,
including transitions, effects, and rendering.
"""

import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
from moviepy.editor import (
    AudioFileClip,
    ColorClip,
    CompositeVideoClip,
    ImageClip,
    TextClip,
    VideoClip,
    concatenate_videoclips,
)
from moviepy.video.fx.all import fadein, fadeout
from PIL import Image, ImageDraw, ImageFont

from core.logger import Logger
from core.utils import ensure_directory


@dataclass
class VideoConfig:
    """Configuration for video composition."""
    
    # Video properties
    width: int = 1280
    height: int = 720
    fps: int = 24
    bg_color: str = '#1a1a2e'
    bg_image: Optional[str] = None
    
    # Text properties
    font: str = 'Meiryo'
    font_size: int = 48
    font_color: str = '#ffffff'
    text_position: str = 'center'  # 'center', 'top', 'bottom', or (x, y) coordinates
    text_align: str = 'center'     # 'left', 'center', 'right'
    
    # Output settings
    output_dir: str = 'output/videos'
    format: str = 'mp4'
    codec: str = 'libx264'
    audio_codec: str = 'aac'
    bitrate: Optional[str] = None
    audio_bitrate: str = '192k'
    
    # Effects
    fade_in: float = 0.5  # seconds
    fade_out: float = 0.5  # seconds
    
    # Advanced settings
    temp_dir: str = 'temp'
    keep_temp_files: bool = False
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        # Ensure numeric values are within valid ranges
        self.width = max(1, int(self.width))
        self.height = max(1, int(self.height))
        self.fps = max(1, min(60, int(self.fps)))
        self.font_size = max(8, int(self.font_size))
        self.fade_in = max(0.0, float(self.fade_in))
        self.fade_out = max(0.0, float(self.fade_out))
        
        # Normalize color strings
        self.bg_color = self.normalize_color(self.bg_color)
        self.font_color = self.normalize_color(self.font_color)
        
        # Ensure output directory exists
        ensure_directory(self.output_dir)
        ensure_directory(self.temp_dir)
    
    @staticmethod
    def normalize_color(color: str) -> str:
        """Normalize a color string to #RRGGBB format.
        
        Args:
            color: Color string in various formats (#RGB, #RRGGBB, color names, etc.)
            
        Returns:
            Normalized color string in #RRGGBB format.
        """
        # If already in #RRGGBB format, return as is
        if isinstance(color, str) and color.startswith('#') and len(color) in (4, 7, 9):
            # Convert #RGB to #RRGGBB
            if len(color) == 4:
                return f'#{color[1]*2}{color[2]*2}{color[3]*2}'
            return color
        
        # Try to convert color names to hex
        try:
            from PIL import ImageColor
            return ImageColor.getrgb(color)
        except (ValueError, ImportError):
            # Default to white if color is invalid
            return '#ffffff'


class VideoComposer:
    """Class for composing videos with text, images, and audio."""
    
    def __init__(self, config: Optional[VideoConfig] = None):
        """Initialize the video composer with the given configuration.
        
        Args:
            config: Optional VideoConfig instance. If not provided, defaults are used.
        """
        self.config = config if config is not None else VideoConfig()
        self.logger = Logger.get_instance(__name__)
        self._temp_files = []  # Track temporary files for cleanup
    
    def __del__(self):
        """Clean up temporary files when the object is destroyed."""
        self.cleanup()
    
    def create_background_clip(self, duration: float) -> VideoClip:
        """Create a background clip for the video.
        
        Args:
            duration: Duration of the clip in seconds.
            
        Returns:
            A VideoClip representing the background.
        """
        if self.config.bg_image and os.path.exists(self.config.bg_image):
            try:
                # Create a clip from the background image
                bg_clip = ImageClip(self.config.bg_image)
                
                # Resize to match output dimensions while maintaining aspect ratio
                bg_clip = bg_clip.resize(
                    width=self.config.width,
                    height=self.config.height
                )
                
                # Set duration
                bg_clip = bg_clip.set_duration(duration)
                
                return bg_clip
                
            except Exception as e:
                self.logger.warning(f"Failed to load background image: {e}. Using solid color instead.")
        
        # Fall back to solid color background
        return ColorClip(
            size=(self.config.width, self.config.height),
            color=self.config.bg_color,
            duration=duration
        )
    
    def create_text_clip(
        self,
        text: str,
        duration: float,
        position: Optional[Union[str, Tuple[float, float]]] = None,
        **kwargs
    ) -> TextClip:
        """Create a text clip with the given text and style.
        
        Args:
            text: The text to display.
            duration: Duration of the clip in seconds.
            position: Position of the text ('center', 'top', 'bottom', or (x, y) coordinates).
            **kwargs: Additional styling options.
            
        Returns:
            A TextClip with the specified text and style.
        """
        if not text.strip():
            text = " "  # Empty string can cause issues, use space instead
        
        # Merge default style with any overrides
        style = {
            'font': self.config.font,
            'fontsize': self.config.font_size,
            'color': self.config.font_color,
            'align': self.config.text_align,
            'method': 'caption',  # Enables automatic line wrapping
            'size': (self.config.width * 0.9, None),  # 90% of video width
        }
        style.update(kwargs)
        
        # Create the text clip
        try:
            txt_clip = TextClip(text, **{k: v for k, v in style.items() if v is not None})
            
            # Set position
            position = position or self.config.text_position
            if position == 'center':
                txt_clip = txt_clip.set_position('center')
            elif position == 'top':
                txt_clip = txt_clip.set_position(('center', 0.1 * self.config.height))
            elif position == 'bottom':
                txt_clip = txt_clip.set_position(('center', self.config.height * 0.8))
            elif isinstance(position, (tuple, list)) and len(position) == 2:
                txt_clip = txt_clip.set_position(position)
            
            # Set duration
            txt_clip = txt_clip.set_duration(duration)
            
            return txt_clip
            
        except Exception as e:
            self.logger.error(f"Failed to create text clip: {e}")
            # Return an empty clip if text rendering fails
            return ColorClip(
                size=(1, 1),
                color=(0, 0, 0, 0),  # Transparent
                duration=duration
            )
    
    def create_video_with_audio(
        self,
        text: str,
        audio_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None,
        **kwargs
    ) -> bool:
        """Create a video with the given text and audio.
        
        Args:
            text: The text to display in the video.
            audio_path: Path to the audio file.
            output_path: Path to save the output video. If None, a temp file is used.
            **kwargs: Additional options to override the config.
            
        Returns:
            True if successful, False otherwise.
        """
        audio_path = Path(audio_path)
        if not audio_path.exists():
            self.logger.error(f"Audio file not found: {audio_path}")
            return False
        
        # Use a temporary file if no output path is provided
        temp_output = output_path is None
        if temp_output:
            output_path = Path(self.config.temp_dir) / f"output_{os.urandom(4).hex()}.{self.config.format}"
        else:
            output_path = Path(output_path)
        
        try:
            # Load the audio file
            audio_clip = AudioFileClip(str(audio_path))
            duration = audio_clip.duration
            
            # Create background and text clips
            bg_clip = self.create_background_clip(duration)
            txt_clip = self.create_text_clip(text, duration, **kwargs)
            
            # Create a composite video
            video = CompositeVideoClip([bg_clip, txt_clip])
            video = video.set_audio(audio_clip)
            
            # Apply fade effects if specified
            if self.config.fade_in > 0:
                video = video.fx(fadein, self.config.fade_in)
            if self.config.fade_out > 0:
                video = video.fx(fadeout, self.config.fade_out)
            
            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write the video file
            video.write_videofile(
                str(output_path),
                fps=self.config.fps,
                codec=self.config.codec,
                audio_codec=self.config.audio_codec,
                bitrate=self.config.bitrate,
                audio_bitrate=self.config.audio_bitrate,
                threads=4,
                logger=None  # Disable progress bar
            )
            
            self.logger.info(f"Video created: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error creating video: {e}", exc_info=True)
            # Clean up any partial output file
            if output_path.exists():
                try:
                    output_path.unlink()
                except Exception as e:
                    self.logger.warning(f"Failed to delete partial output: {e}")
            return False
            
        finally:
            # Clean up resources
            if 'audio_clip' in locals():
                audio_clip.close()
            if 'video' in locals():
                video.close()
            
            # Clean up temporary files if needed
            if not self.config.keep_temp_files and temp_output and output_path.exists():
                try:
                    output_path.unlink()
                except Exception as e:
                    self.logger.warning(f"Failed to delete temporary file: {e}")
    
    def cleanup(self) -> None:
        """Clean up temporary files."""
        if not self.config.keep_temp_files:
            for temp_file in self._temp_files:
                try:
                    if os.path.exists(temp_file):
                        os.unlink(temp_file)
                except Exception as e:
                    self.logger.warning(f"Failed to delete temporary file {temp_file}: {e}")
            
            self._temp_files = []
    
    def _create_temp_file(self, suffix: str = '.tmp') -> str:
        """Create a temporary file and track it for cleanup.
        
        Args:
            suffix: File extension/suffix.
            
        Returns:
            Path to the created temporary file.
        """
        ensure_directory(self.config.temp_dir)
        fd, path = tempfile.mkstemp(suffix=suffix, dir=self.config.temp_dir)
        os.close(fd)  # Close the file descriptor as we'll open it again later
        self._temp_files.append(path)
        return path
