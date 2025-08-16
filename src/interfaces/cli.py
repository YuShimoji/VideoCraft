"""
Command-line interface for AutoVideoCraft.

This module provides a command-line interface for the AutoVideoCraft application,
allowing users to generate videos from scripts with various options.
"""

# Bootstrapping sys.path for direct execution (e.g., `python src/interfaces/cli.py`)
import os
import sys
from pathlib import Path

_THIS_FILE = Path(__file__).resolve()
_SRC_DIR = _THIS_FILE.parents[1]  # .../src
_PROJECT_ROOT = _SRC_DIR.parent
for p in (str(_SRC_DIR), str(_PROJECT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import argparse
import json
import logging
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from core.config import Config
from core.logger import Logger
from modules.audio.gtts import GTTSGenerator
from modules.text.parser import ScriptParser, Section, SectionType
from modules.video.composer import VideoComposer, VideoConfig


class AutoVideoCraftCLI:
    """Command-line interface for AutoVideoCraft."""
    
    def __init__(self):
        """Initialize the CLI application."""
        self.parser = self._create_parser()
        self.config = None
        self.logger = Logger.get_instance(__name__)
        self.audio_generator = None
        self.video_composer = None
        self.script_parser = None
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """Create and configure the argument parser.
        
        Returns:
            Configured ArgumentParser instance.
        """
        parser = argparse.ArgumentParser(
            description='AutoVideoCraft - Automated Video Generation from Scripts',
            formatter_class=argparse.ArgumentDefaultsHelpFormatter
        )
        
        # Main arguments
        parser.add_argument(
            'script',
            nargs='?',
            help='Path to the script file to process',
            default=None
        )
        
        # Configuration options
        config_group = parser.add_argument_group('Configuration')
        config_group.add_argument(
            '-c', '--config',
            help='Path to a configuration file',
            default='config.json'
        )
        config_group.add_argument(
            '--save-config',
            help='Save the current configuration to a file and exit',
            metavar='FILE'
        )
        
        # Audio options
        audio_group = parser.add_argument_group('Audio Options')
        audio_group.add_argument(
            '--audio-engine',
            choices=['gtts', 'voicevox', 'polly'],
            help='Text-to-speech engine to use',
            default='gtts'
        )
        audio_group.add_argument(
            '--language',
            help='Language code for text-to-speech (e.g., en, ja)',
            default='ja'
        )
        audio_group.add_argument(
            '--voice',
            help='Voice to use for text-to-speech',
            default='default'
        )
        audio_group.add_argument(
            '--speed',
            type=float,
            help='Speech rate (0.5 to 2.0)',
            default=1.0
        )
        
        # Video options
        video_group = parser.add_argument_group('Video Options')
        video_group.add_argument(
            '-o', '--output',
            help='Output file path',
            default=None
        )
        video_group.add_argument(
            '--width',
            type=int,
            help='Video width in pixels',
            default=1280
        )
        video_group.add_argument(
            '--height',
            type=int,
            help='Video height in pixels',
            default=720
        )
        video_group.add_argument(
            '--fps',
            type=int,
            help='Frames per second',
            default=24
        )
        video_group.add_argument(
            '--bg-color',
            help='Background color (name or hex code)',
            default='#1a1a2e'
        )
        video_group.add_argument(
            '--font',
            help='Font family to use for text',
            default='Meiryo'
        )
        video_group.add_argument(
            '--font-size',
            type=int,
            help='Base font size in pixels',
            default=48
        )
        video_group.add_argument(
            '--font-color',
            help='Text color (name or hex code)',
            default='#ffffff'
        )
        video_group.add_argument(
            '--fade-in',
            type=float,
            help='Fade-in duration in seconds for each section',
            default=0.5
        )
        video_group.add_argument(
            '--fade-out',
            type=float,
            help='Fade-out duration in seconds for each section',
            default=0.5
        )
        
        # Output options
        output_group = parser.add_argument_group('Output Options')
        output_group.add_argument(
            '--format',
            choices=['mp4', 'avi', 'mov', 'gif'],
            help='Output video format',
            default='mp4'
        )
        output_group.add_argument(
            '--quality',
            type=int,
            choices=range(1, 11),
            help='Output quality (1-10, 10=best)',
            default=8
        )
        output_group.add_argument(
            '--temp-dir',
            help='Directory for temporary files',
            default='temp'
        )
        output_group.add_argument(
            '--keep-temp',
            action='store_true',
            help='Keep temporary files after processing'
        )
        output_group.add_argument(
            '--crossfade',
            type=float,
            default=0.0,
            help='Crossfade duration in seconds when concatenating sections (0 to disable)'
        )
        
        # Logging options
        log_group = parser.add_argument_group('Logging')
        log_group.add_argument(
            '-v', '--verbose',
            action='count',
            default=0,
            help='Increase verbosity (can be used multiple times)'
        )
        log_group.add_argument(
            '-q', '--quiet',
            action='store_true',
            help='Suppress non-error output'
        )
        log_group.add_argument(
            '--log-file',
            help='Log file path',
            default='autovideocraft.log'
        )
        
        return parser
    
    def _setup_logging(self, args):
        """Configure logging based on command-line arguments."""
        # Determine log level
        if args.quiet:
            log_level = logging.ERROR
        elif args.verbose >= 2:
            log_level = logging.DEBUG
        elif args.verbose == 1:
            log_level = logging.INFO
        else:
            log_level = logging.WARNING
        
        # Configure logger
        Logger(
            name=__name__,
            log_level=log_level,
            log_file=args.log_file
        )
        
        # Log the command line
        self.logger.debug(f"Command: {' '.join(sys.argv)}")
    
    def _load_config(self, config_path: str) -> Config:
        """Load configuration from a file.
        
        Args:
            config_path: Path to the configuration file.
            
        Returns:
            Loaded Config object.
        """
        try:
            config = Config(config_path)
            self.logger.info(f"Loaded configuration from {config_path}")
            return config
        except Exception as e:
            self.logger.warning(f"Failed to load config from {config_path}: {e}")
            self.logger.info("Using default configuration")
            return Config()  # Use defaults
    
    def _save_config(self, config: Config, path: str) -> None:
        """Save the current configuration to a file.
        
        Args:
            config: Config object to save.
            path: Path to save the configuration to.
        """
        try:
            config.save(path)
            self.logger.info(f"Configuration saved to {path}")
        except Exception as e:
            self.logger.error(f"Failed to save configuration to {path}: {e}")
            sys.exit(1)
    
    def _init_audio_generator(self, args) -> None:
        """Initialize the audio generator based on configuration."""
        try:
            if args.audio_engine == 'gtts':
                self.audio_generator = GTTSGenerator(
                    lang=args.language,
                    slow=args.speed < 0.8,
                    tld='com',
                    timeout=10,
                    retries=3
                )
                self.logger.info(f"Initialized gTTS audio generator (language: {args.language})")
            else:
                self.logger.error(f"Unsupported audio engine: {args.audio_engine}")
                sys.exit(1)
                
        except Exception as e:
            self.logger.error(f"Failed to initialize audio generator: {e}")
            sys.exit(1)
    
    def _init_video_composer(self, args) -> None:
        """Initialize the video composer based on configuration."""
        try:
            video_config = VideoConfig(
                width=args.width,
                height=args.height,
                fps=args.fps,
                bg_color=args.bg_color,
                font=args.font,
                font_size=args.font_size,
                font_color=args.font_color,
                fade_in=args.fade_in,
                fade_out=args.fade_out,
                output_dir=os.path.dirname(args.output) if args.output else 'output',
                format=args.format,
                temp_dir=args.temp_dir,
                keep_temp_files=args.keep_temp
            )
            
            self.video_composer = VideoComposer(video_config)
            self.logger.info(f"Initialized video composer ({args.width}x{args.height} @ {args.fps}fps)")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize video composer: {e}")
            sys.exit(1)
    
    def _init_script_parser(self) -> None:
        """Initialize the script parser."""
        self.script_parser = ScriptParser()
    
    def _process_script(self, script_path: str) -> List[Section]:
        """Process a script file into sections.
        
        Args:
            script_path: Path to the script file.
            
        Returns:
            List of parsed sections.
        """
        try:
            sections = self.script_parser.parse_file(script_path)
            self.logger.info(f"Parsed {len(sections)} sections from {script_path}")
            return sections
        except Exception as e:
            self.logger.error(f"Failed to parse script {script_path}: {e}")
            sys.exit(1)
    
    def _generate_audio_for_section(self, section: Section, output_dir: str) -> Optional[str]:
        """Generate audio for a script section.
        
        Args:
            section: The script section to generate audio for.
            output_dir: Directory to save the audio file.
            
        Returns:
            Path to the generated audio file, or None if generation failed.
        """
        if not section.content.strip():
            return None
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate a unique filename based on section content
        import hashlib
        content_hash = hashlib.md5(section.content.encode('utf-8')).hexdigest()
        output_path = os.path.join(output_dir, f"audio_{content_hash}.mp3")
        
        # Skip if file already exists
        if os.path.exists(output_path):
            self.logger.debug(f"Using cached audio: {output_path}")
            return output_path
        
        # Generate audio
        self.logger.info(f"Generating audio for section: {section.content[:50]}...")
        success, duration = self.audio_generator.generate(section.content, output_path)
        
        if success:
            self.logger.info(f"Generated {duration:.2f}s of audio: {output_path}")
            return output_path
        else:
            self.logger.error(f"Failed to generate audio for section")
            return None
    
    def _create_video_for_section(self, section: Section, audio_path: str, output_path: str) -> bool:
        """Create a video for a script section.
        
        Args:
            section: The script section to create video for.
            audio_path: Path to the audio file.
            output_path: Path to save the output video.
            
        Returns:
            True if successful, False otherwise.
        """
        self.logger.info(f"Creating video for section: {section.content[:50]}...")
        
        # Determine text position
        position = section.style.position or 'center'
        
        # Create video with the section content and audio
        return self.video_composer.create_video_with_audio(
            text=section.content,
            audio_path=audio_path,
            output_path=output_path,
            font=section.style.font,
            fontsize=section.style.size,
            color=section.style.color,
            position=position,
            align=section.style.align
        )
    
    def run(self) -> int:
        """Run the CLI application.
        
        Returns:
            Exit code (0 for success, non-zero for error).
        """
        # Parse command-line arguments
        args = self.parser.parse_args()
        
        # Set up logging
        self._setup_logging(args)
        
        # Load configuration
        self.config = self._load_config(args.config)
        
        # Save configuration and exit if requested
        if args.save_config:
            self._save_config(self.config, args.save_config)
            return 0
        
        # Check if script is provided
        if not args.script:
            self.parser.print_help()
            self.logger.error("No script file provided")
            return 1
        
        # Initialize components
        self._init_audio_generator(args)
        self._init_video_composer(args)
        self._init_script_parser()
        
        # Process the script
        sections = self._process_script(args.script)
        if not sections:
            self.logger.error("No valid sections found in the script")
            return 1
        
        # Create output directory
        output_dir = os.path.dirname(args.output) if args.output else 'output'
        os.makedirs(output_dir, exist_ok=True)
        
        # Process each section
        success = True
        output_files = []
        
        for i, section in enumerate(sections):
            # Skip non-content sections
            if section.section_type in (SectionType.COMMENT, SectionType.UNKNOWN):
                continue
            
            # Generate audio
            audio_path = self._generate_audio_for_section(
                section,
                os.path.join(output_dir, 'audio')
            )
            
            if not audio_path:
                self.logger.warning(f"Skipping section {i+1} due to audio generation failure")
                success = False
                continue
            
            # Create video
            section_output = os.path.join(
                output_dir,
                f"section_{i+1:03d}.{args.format}"
            )
            
            if not self._create_video_for_section(section, audio_path, section_output):
                self.logger.warning(f"Failed to create video for section {i+1}")
                success = False
                continue
            
            output_files.append(section_output)
        
        # Combine sections if there are multiple videos
        if len(output_files) > 1 and args.output:
            self.logger.info(f"Combining {len(output_files)} sections into final video...")
            try:
                from moviepy.editor import concatenate_videoclips, CompositeVideoClip, VideoFileClip

                clips = [VideoFileClip(f) for f in output_files]

                # Apply crossfade by building a composite timeline if specified
                if args.crossfade and args.crossfade > 0:
                    d = float(args.crossfade)
                    timeline = []
                    current_t = 0.0
                    if clips:
                        clips[0] = clips[0].set_start(0)
                        timeline.append(clips[0])
                        current_t = clips[0].duration
                    for i in range(1, len(clips)):
                        # Start this clip d seconds before the previous clip ends
                        start_t = max(0.0, current_t - d)
                        clip_i = clips[i].set_start(start_t).crossfadein(d)
                        timeline.append(clip_i)
                        # Overlap reduces total timeline by d
                        current_t = start_t + clips[i].duration
                    final_clip = CompositeVideoClip(timeline)
                    final_clip = final_clip.set_duration(current_t)
                else:
                    final_clip = concatenate_videoclips(clips)
                final_clip.write_videofile(
                    args.output,
                    codec='libx264',
                    audio_codec='aac',
                    fps=args.fps,
                    remove_temp=True
                )
                
                self.logger.info(f"Successfully created final video: {args.output}")
                
                # Clean up individual section videos
                for f in output_files:
                    try:
                        os.unlink(f)
                    except Exception as e:
                        self.logger.warning(f"Failed to delete temporary file {f}: {e}")
                
            except Exception as e:
                self.logger.error(f"Failed to combine videos: {e}")
                success = False
        
        # Clean up
        if hasattr(self, 'video_composer'):
            self.video_composer.cleanup()
        
        return 0 if success else 1


def main() -> int:
    """Main entry point for the CLI.
    
    Returns:
        Exit code (0 for success, non-zero for error).
    """
    try:
        cli = AutoVideoCraftCLI()
        return cli.run()
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
