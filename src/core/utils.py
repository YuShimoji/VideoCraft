"""
Utility functions for AutoVideoCraft.

This module contains various utility functions used throughout the application,
including file operations, string manipulation, and other helper functions.
"""

import os
import sys
import shutil
import tempfile
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union, Callable
from datetime import datetime


def ensure_directory(path: Union[str, Path], clear: bool = False) -> Path:
    """Ensure a directory exists, optionally clearing it.
    
    Args:
        path: Path to the directory.
        clear: If True, remove the directory and its contents if it exists.
        
    Returns:
        Path object for the directory.
    """
    path = Path(path).resolve()
    
    if clear and path.exists():
        shutil.rmtree(path, ignore_errors=True)
    
    path.mkdir(parents=True, exist_ok=True)
    return path


def create_temp_dir(prefix: str = 'avc_') -> str:
    """Create a temporary directory with the given prefix.
    
    Args:
        prefix: Prefix for the temporary directory name.
        
    Returns:
        Path to the created temporary directory.
    """
    return tempfile.mkdtemp(prefix=prefix)


def file_hash(file_path: Union[str, Path], algorithm: str = 'sha256') -> str:
    """Calculate the hash of a file.
    
    Args:
        file_path: Path to the file.
        algorithm: Hash algorithm to use (default: 'sha256').
        
    Returns:
        The hexadecimal digest of the file's hash.
    """
    file_path = Path(file_path)
    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    hash_func = getattr(hashlib, algorithm.lower(), hashlib.sha256)
    
    with open(file_path, 'rb') as f:
        file_hash_obj = hash_func()
        for chunk in iter(lambda: f.read(4096), b''):
            file_hash_obj.update(chunk)
    
    return file_hash_obj.hexdigest()


def format_duration(seconds: float) -> str:
    """Format a duration in seconds as a human-readable string.
    
    Args:
        seconds: Duration in seconds.
        
    Returns:
        Formatted duration string (e.g., '1h 23m 45s').
    """
    seconds = int(round(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0 or hours > 0:
        parts.append(f"{minutes:02d}m")
    parts.append(f"{seconds:02d}s")
    
    return ' '.join(parts)


def parse_timecode(timecode: str) -> float:
    """Parse a timecode string into seconds.
    
    Supports formats: 'HH:MM:SS.mmm', 'MM:SS.mmm', 'SS.mmm'
    
    Args:
        timecode: Timecode string to parse.
        
    Returns:
        Time in seconds.
    """
    parts = timecode.replace(',', '.').split(':')
    parts = [float(part) for part in parts]
    
    if len(parts) == 3:  # HH:MM:SS.mmm
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    elif len(parts) == 2:  # MM:SS.mmm
        return parts[0] * 60 + parts[1]
    elif len(parts) == 1:  # SS.mmm
        return parts[0]
    else:
        raise ValueError(f"Invalid timecode format: {timecode}")


def format_timecode(seconds: float, use_millis: bool = True) -> str:
    """Format seconds as a timecode string.
    
    Args:
        seconds: Time in seconds.
        use_millis: Whether to include milliseconds in the output.
        
    Returns:
        Formatted timecode string (e.g., '01:23:45.678' or '01:23:45').
    """
    seconds = float(seconds)
    hours, remainder = divmod(int(seconds), 3600)
    minutes, seconds = divmod(remainder, 60)
    millis = int((seconds - int(seconds)) * 1000)
    
    if use_millis:
        return f"{hours:02d}:{minutes:02d}:{int(seconds):02d}.{millis:03d}"
    else:
        return f"{hours:02d}:{minutes:02d}:{int(seconds):02d}"


def get_file_size(path: Union[str, Path], human_readable: bool = True) -> Union[int, str]:
    """Get the size of a file.
    
    Args:
        path: Path to the file.
        human_readable: If True, return a human-readable string.
        
    Returns:
        File size in bytes or as a human-readable string.
    """
    path = Path(path)
    size = path.stat().st_size
    
    if not human_readable:
        return size
    
    # Convert to human-readable format
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            break
        size /= 1024.0
    
    return f"{size:.1f} {unit}"


def is_ffmpeg_available() -> bool:
    """Check if FFmpeg is available in the system PATH.
    
    Returns:
        True if FFmpeg is available, False otherwise.
    """
    import shutil
    return shutil.which('ffmpeg') is not None


def is_imagemagick_available() -> bool:
    """Check if ImageMagick is available in the system PATH.
    
    Returns:
        True if ImageMagick is available, False otherwise.
    """
    import shutil
    return shutil.which('magick') is not None or shutil.which('convert') is not None


def get_project_root() -> Path:
    """Get the root directory of the project.
    
    Returns:
        Path to the project root directory.
    """
    # This assumes this file is in the src/core directory
    return Path(__file__).parent.parent.parent.resolve()


def get_asset_path(*path_parts: str) -> Path:
    """Get the path to an asset file.
    
    Args:
        *path_parts: Path components relative to the assets directory.
        
    Returns:
        Path to the asset file.
    """
    return get_project_root() / 'assets' / Path(*path_parts)


def get_data_path(*path_parts: str) -> Path:
    """Get the path to a data file.
    
    Args:
        *path_parts: Path components relative to the data directory.
        
    Returns:
        Path to the data file.
    """
    return get_project_root() / 'data' / Path(*path_parts)
