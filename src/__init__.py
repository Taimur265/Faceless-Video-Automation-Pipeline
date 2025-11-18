"""
Faceless Video Automation Pipeline

A complete solution for generating videos from text prompts
without manual editing.
"""

__version__ = "1.0.0"
__author__ = "Video Automation Team"

from .config import Config
from .pipeline import VideoPipeline
from .script_parser import ScriptParser

__all__ = ["Config", "VideoPipeline", "ScriptParser"]
