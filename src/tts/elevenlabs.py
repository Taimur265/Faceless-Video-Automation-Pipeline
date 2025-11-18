"""
ElevenLabs TTS provider implementation.
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from pydub import AudioSegment

from .base import TTSProvider, TTSResult


class ElevenLabsTTS(TTSProvider):
    """ElevenLabs Text-to-Speech provider."""

    BASE_URL = "https://api.elevenlabs.io/v1"

    def __init__(
        self,
        api_key: Optional[str] = None,
        voice_id: str = "21m00Tcm4TlvDq8ikWAM",  # Rachel
        model: str = "eleven_monolingual_v1",
        stability: float = 0.5,
        similarity_boost: float = 0.75,
        **kwargs
    ):
        """
        Initialize ElevenLabs TTS.

        Args:
            api_key: ElevenLabs API key (or set ELEVENLABS_API_KEY env var)
            voice_id: Voice ID to use
            model: Model ID
            stability: Voice stability (0-1)
            similarity_boost: Similarity boost (0-1)
        """
        super().__init__(**kwargs)

        self.api_key = api_key or os.getenv("ELEVENLABS_API_KEY")
        if not self.api_key:
            raise ValueError(
                "ElevenLabs API key required. Set ELEVENLABS_API_KEY or pass api_key."
            )

        self.voice_id = voice_id
        self.model = model
        self.stability = stability
        self.similarity_boost = similarity_boost

        self.headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key,
        }

    def generate(
        self,
        text: str,
        output_path: Path,
        voice_id: Optional[str] = None,
        **kwargs
    ) -> TTSResult:
        """
        Generate speech using ElevenLabs API.

        Args:
            text: Text to convert to speech
            output_path: Path to save the audio file
            voice_id: Optional voice ID override
            **kwargs: Additional options (stability, similarity_boost, model)

        Returns:
            TTSResult with audio path and metadata
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Preprocess text
        text = self.preprocess_text(text)

        # Use provided voice_id or default
        vid = voice_id or self.voice_id

        # Build request
        url = f"{self.BASE_URL}/text-to-speech/{vid}"

        payload = {
            "text": text,
            "model_id": kwargs.get("model", self.model),
            "voice_settings": {
                "stability": kwargs.get("stability", self.stability),
                "similarity_boost": kwargs.get("similarity_boost", self.similarity_boost),
            }
        }

        # Make request
        response = requests.post(url, json=payload, headers=self.headers)

        if response.status_code != 200:
            raise Exception(
                f"ElevenLabs API error: {response.status_code} - {response.text}"
            )

        # Save audio
        mp3_path = output_path.with_suffix('.mp3')
        with open(mp3_path, 'wb') as f:
            f.write(response.content)

        # Get duration
        audio = AudioSegment.from_mp3(mp3_path)
        duration = len(audio) / 1000.0

        # Convert to WAV if needed
        if output_path.suffix.lower() == '.wav':
            audio.export(output_path, format='wav')
            mp3_path.unlink()
            final_path = output_path
        else:
            final_path = mp3_path

        return TTSResult(
            audio_path=final_path,
            duration=duration,
            text=text,
            metadata={
                "provider": "elevenlabs",
                "voice_id": vid,
                "model": kwargs.get("model", self.model),
            }
        )

    def get_voices(self) -> List[Dict[str, Any]]:
        """Get available ElevenLabs voices."""
        url = f"{self.BASE_URL}/voices"

        response = requests.get(url, headers={"xi-api-key": self.api_key})

        if response.status_code != 200:
            raise Exception(f"Failed to get voices: {response.text}")

        data = response.json()
        return data.get("voices", [])

    def get_voice_info(self, voice_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific voice."""
        url = f"{self.BASE_URL}/voices/{voice_id}"

        response = requests.get(url, headers={"xi-api-key": self.api_key})

        if response.status_code == 404:
            return None

        if response.status_code != 200:
            raise Exception(f"Failed to get voice info: {response.text}")

        return response.json()

    def get_user_info(self) -> Dict[str, Any]:
        """Get user subscription info."""
        url = f"{self.BASE_URL}/user"

        response = requests.get(url, headers={"xi-api-key": self.api_key})

        if response.status_code != 200:
            raise Exception(f"Failed to get user info: {response.text}")

        return response.json()
