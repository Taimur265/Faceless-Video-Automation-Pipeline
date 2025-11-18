"""
Base class for Text-to-Speech providers.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class TTSResult:
    """Result from TTS generation."""

    audio_path: Path
    duration: float
    text: str
    metadata: Dict[str, Any]


class TTSProvider(ABC):
    """Abstract base class for TTS providers."""

    def __init__(self, **kwargs):
        """Initialize the TTS provider."""
        self.config = kwargs

    @abstractmethod
    def generate(
        self,
        text: str,
        output_path: Path,
        **kwargs
    ) -> TTSResult:
        """
        Generate speech from text.

        Args:
            text: Text to convert to speech
            output_path: Path to save the audio file
            **kwargs: Provider-specific options

        Returns:
            TTSResult with audio path and metadata
        """
        pass

    @abstractmethod
    def get_voices(self) -> List[Dict[str, Any]]:
        """
        Get available voices.

        Returns:
            List of voice dictionaries with id, name, etc.
        """
        pass

    @abstractmethod
    def get_voice_info(self, voice_id: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a specific voice.

        Args:
            voice_id: Voice identifier

        Returns:
            Voice information dictionary or None
        """
        pass

    def estimate_duration(self, text: str) -> float:
        """
        Estimate audio duration for text.

        Default implementation: ~150 words per minute.

        Args:
            text: Input text

        Returns:
            Estimated duration in seconds
        """
        words = len(text.split())
        return (words / 150) * 60

    def preprocess_text(self, text: str) -> str:
        """
        Preprocess text before TTS generation.

        Args:
            text: Raw input text

        Returns:
            Preprocessed text
        """
        # Remove extra whitespace
        text = ' '.join(text.split())

        # Ensure proper sentence endings
        if text and text[-1] not in '.!?':
            text += '.'

        return text
