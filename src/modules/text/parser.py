"""
Script parsing module for AutoVideoCraft.

This module provides functionality for parsing script files that define the content
and structure of the video, including text, timing, and styling information.
"""

import os
import re
from dataclasses import dataclass, field
from enum import Enum, auto
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from core.logger import Logger


class SectionType(Enum):
    """Types of script sections."""
    TITLE = auto()
    PARAGRAPH = auto()
    DIALOGUE = auto()
    IMAGE = auto()
    VIDEO = auto()
    AUDIO = auto()
    COMMAND = auto()
    COMMENT = auto()
    UNKNOWN = auto()


@dataclass
class TextStyle:
    """Text styling options for script content."""
    font: Optional[str] = None
    size: Optional[int] = None
    color: Optional[str] = None
    bold: bool = False
    italic: bool = False
    underline: bool = False
    align: Optional[str] = None  # 'left', 'center', 'right'
    position: Optional[Tuple[float, float]] = None  # (x, y) coordinates or percentage strings
    
    def update(self, other: 'TextStyle') -> 'TextStyle':
        """Update this style with non-None values from another style."""
        for key, value in vars(other).items():
            if value is not None:
                setattr(self, key, value)
        return self


@dataclass
class Section:
    """A section of the script with content and metadata."""
    section_type: SectionType
    content: str
    style: TextStyle = field(default_factory=TextStyle)
    metadata: Dict[str, Any] = field(default_factory=dict)
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    
    @property
    def duration(self) -> Optional[float]:
        """Get the duration of this section in seconds, if available."""
        if self.start_time is not None and self.end_time is not None:
            return self.end_time - self.start_time
        return None


class ScriptParser:
    """Parser for script files that define video content.
    
    The script file uses a simple markup language to define sections, styling,
    and timing information.
    """
    
    # Regular expressions for parsing script commands and sections
    SECTION_PATTERN = re.compile(
        r'^\s*#+\s*(?P<type>[A-Za-z]+)(?:\s*\((?P<params>.*?)\))?\s*$',
        re.IGNORECASE
    )
    PARAM_PATTERN = re.compile(
        r'(?P<key>[a-z_]+)=(?P<value>"[^"]*?"|\".*?\"|\S+)',
        re.IGNORECASE
    )
    STYLE_PATTERN = re.compile(
        r'(?P<key>font|size|color|align|position|bold|italic|underline):\s*(?P<value>\S.*?)(?=\s+\w+:|$)'
    )
    
    def __init__(self, config: Optional[Dict] = None):
        """Initialize the script parser.
        
        Args:
            config: Optional configuration dictionary.
        """
        self.config = config or {}
        self.logger = Logger.get_instance(__name__)
        self._current_style = TextStyle()
        self._default_styles = self._get_default_styles()
    
    def _get_default_styles(self) -> Dict[SectionType, TextStyle]:
        """Get default styles for different section types."""
        return {
            SectionType.TITLE: TextStyle(
                font='Meiryo',
                size=72,
                color='#ffffff',
                bold=True,
                align='center'
            ),
            SectionType.PARAGRAPH: TextStyle(
                font='Meiryo',
                size=48,
                color='#ffffff',
                align='center'
            ),
            SectionType.DIALOGUE: TextStyle(
                font='Meiryo',
                size=42,
                color='#ffffcc',
                italic=True,
                align='center'
            ),
            SectionType.IMAGE: TextStyle(
                font='Meiryo',
                size=36,
                color='#ccccff',
                align='center'
            )
        }
    
    def parse_file(self, file_path: Union[str, Path]) -> List[Section]:
        """Parse a script file into sections.
        
        Args:
            file_path: Path to the script file.
            
        Returns:
            A list of Section objects representing the parsed content.
        """
        file_path = Path(file_path)
        if not file_path.exists():
            self.logger.error(f"Script file not found: {file_path}")
            return []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return self.parse(content)
            
        except Exception as e:
            self.logger.error(f"Error parsing script file {file_path}: {e}", exc_info=True)
            return []
    
    def parse(self, content: str) -> List[Section]:
        """Parse script content into sections.
        
        Args:
            content: The script content as a string.
            
        Returns:
            A list of Section objects representing the parsed content.
        """
        sections = []
        current_section = None
        current_content = []
        
        # Process each line
        for line in content.splitlines():
            line = line.rstrip()
            
            # Skip empty lines between sections
            if not line.strip():
                continue
                
            # Check for section headers
            section_match = self.SECTION_PATTERN.match(line)
            if section_match:
                # Save the previous section if it exists
                if current_section is not None and current_content:
                    current_section.content = '\n'.join(current_content).strip()
                    sections.append(current_section)
                
                # Start a new section
                section_type = self._parse_section_type(section_match.group('type'))
                params = self._parse_params(section_match.group('params') or '')
                
                # Create the new section
                current_section = Section(
                    section_type=section_type,
                    content='',
                    style=self._get_section_style(section_type, params),
                    metadata=params
                )
                current_content = []
                
                # Apply any style overrides
                if 'style' in params:
                    self._apply_style(current_section, params['style'])
                
            else:
                # Add line to the current section or create a default section
                if current_section is None:
                    current_section = Section(
                        section_type=SectionType.PARAGRAPH,
                        content='',
                        style=self._get_section_style(SectionType.PARAGRAPH, {})
                    )
                
                # Clean and add the line
                clean_line = self._clean_line(line)
                if clean_line:
                    current_content.append(clean_line)
        
        # Add the last section if it exists
        if current_section is not None and (current_content or current_section.content):
            if current_content:
                current_section.content = '\n'.join(current_content).strip()
            sections.append(current_section)
        
        # Process timing information if available
        self._process_timing(sections)
        
        return sections
    
    def _parse_section_type(self, type_str: str) -> SectionType:
        """Convert a section type string to a SectionType enum."""
        type_str = type_str.upper()
        try:
            return SectionType[type_str]
        except KeyError:
            self.logger.warning(f"Unknown section type: {type_str}")
            return SectionType.UNKNOWN
    
    def _parse_params(self, param_str: str) -> Dict[str, str]:
        """Parse a parameter string into a dictionary."""
        params = {}
        for match in self.PARAM_PATTERN.finditer(param_str):
            key = match.group('key').lower()
            value = match.group('value')
            
            # Remove quotes if present
            if (value.startswith('"') and value.endswith('"')) or \
               (value.startswith("'") and value.endswith("'")):
                value = value[1:-1]
            
            params[key] = value
        
        return params
    
    def _get_section_style(self, section_type: SectionType, params: Dict) -> TextStyle:
        """Get the style for a section type, with parameter overrides."""
        # Start with default style
        style = TextStyle()
        
        # Apply section type defaults
        if section_type in self._default_styles:
            style.update(self._default_styles[section_type])
        
        # Apply any style overrides from params
        if 'style' in params:
            style_params = self._parse_style(params['style'])
            for key, value in style_params.items():
                if hasattr(style, key):
                    setattr(style, key, value)
        
        return style
    
    def _parse_style(self, style_str: str) -> Dict[str, Any]:
        """Parse a style string into a dictionary of style properties."""
        styles = {}
        
        for match in self.STYLE_PATTERN.finditer(style_str):
            key = match.group('key').lower()
            value = match.group('value')
            
            # Convert value to appropriate type
            if key in ('bold', 'italic', 'underline'):
                value = value.lower() in ('true', 'yes', '1', 'on')
            elif key == 'size':
                try:
                    value = int(value)
                except ValueError:
                    continue
            elif key == 'position':
                # Parse position as (x, y) tuple
                if ',' in value:
                    x, y = value.split(',', 1)
                    try:
                        x = float(x.strip().rstrip('%')) / 100.0 if '%' in x else float(x.strip())
                        y = float(y.strip().rstrip('%')) / 100.0 if '%' in y else float(y.strip())
                        value = (x, y)
                    except ValueError:
                        continue
            
            styles[key] = value
        
        return styles
    
    def _apply_style(self, section: Section, style_str: str) -> None:
        """Apply style parameters to a section."""
        style_params = self._parse_style(style_str)
        
        for key, value in style_params.items():
            if hasattr(section.style, key):
                setattr(section.style, key, value)
    
    def _clean_line(self, line: str) -> str:
        """Clean a single line of script content.
        
        - Trim whitespace
        - Remove simple comment lines starting with '//' or ';'
        - Strip common markdown prefixes ('- ', '* ', '> ')
        - Collapse consecutive whitespace to a single space
        
        Args:
            line: Raw line from the script content.
        
        Returns:
            Cleaned line string. Returns empty string if the line should be skipped.
        """
        if line is None:
            return ''
        s = line.strip()
        if not s:
            return ''
        # Skip comment-only lines
        if s.startswith('//') or s.startswith(';'):
            return ''
        # Remove common list/quote prefixes
        for prefix in ('- ', '* ', '> '):
            if s.startswith(prefix):
                s = s[len(prefix):].lstrip()
                break
        # Normalize whitespace
        s = re.sub(r"\s+", " ", s)
        return s
    
    def _process_timing(self, sections: List[Section]) -> None:
        """Process timing information for sections."""
        current_time = 0.0
        
        for section in sections:
            # Set start time
            section.start_time = current_time
            
            # Calculate duration based on content length (words per minute)
            words = len(section.content.split())
            wpm = float(section.metadata.get('wpm', 150))  # Default: 150 words per minute
            duration = (words / wpm) * 60  # Convert to seconds
            
            # Apply any duration overrides
            if 'duration' in section.metadata:
                try:
                    duration = float(section.metadata['duration'])
                except (ValueError, TypeError):
                    pass
            
            # Ensure minimum duration
            min_duration = float(section.metadata.get('min_duration', 1.0))
            duration = max(duration, min_duration)
            
            # Set end time and update current time
            section.end_time = current_time + duration
            current_time = section.end_time
