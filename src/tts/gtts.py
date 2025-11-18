"""
Google Text-to-Speech (gTTS) provider implementation.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional

from gtts import gTTS
from pydub import AudioSegment

from .base import TTSProvider, TTSResult


class GoogleTTS(TTSProvider):
    """Google Text-to-Speech provider using gTTS library."""

    # Available languages
    LANGUAGES = {
        'en': 'English',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'ru': 'Russian',
        'ja': 'Japanese',
        'ko': 'Korean',
        'zh-CN': 'Chinese (Simplified)',
        'zh-TW': 'Chinese (Traditional)',
        'ar': 'Arabic',
        'hi': 'Hindi',
        'nl': 'Dutch',
        'pl': 'Polish',
        'tr': 'Turkish',
        'vi': 'Vietnamese',
        'th': 'Thai',
        'sv': 'Swedish',
        'da': 'Danish',
        'fi': 'Finnish',
        'no': 'Norwegian',
    }

    def __init__(
        self,
        lang: str = "en",
        slow: bool = False,
        **kwargs
    ):
        """
        Initialize Google TTS.

        Args:
            lang: Language code (e.g., 'en', 'es', 'fr')
            slow: Whether to speak slowly
        """
        super().__init__(**kwargs)

        self.lang = lang
        self.slow = slow

    def generate(
        self,
        text: str,
        output_path: Path,
        **kwargs
    ) -> TTSResult:
        """
        Generate speech using gTTS.

        Args:
            text: Text to convert to speech
            output_path: Path to save the audio file
            **kwargs: Additional options (lang, slow)

        Returns:
            TTSResult with audio path and metadata
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Preprocess text
        text = self.preprocess_text(text)

        # Get options
        lang = kwargs.get('lang', self.lang)
        slow = kwargs.get('slow', self.slow)

        # Generate speech
        tts = gTTS(text=text, lang=lang, slow=slow)

        # Save to MP3
        mp3_path = output_path.with_suffix('.mp3')
        tts.save(str(mp3_path))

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
                "provider": "gtts",
                "lang": lang,
                "slow": slow,
            }
        )

    def get_voices(self) -> List[Dict[str, Any]]:
        """Get available gTTS voices (languages)."""
        return [
            {
                "id": code,
                "name": name,
                "language": name,
            }
            for code, name in self.LANGUAGES.items()
        ]

    def get_voice_info(self, voice_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific voice (language)."""
        if voice_id in self.LANGUAGES:
            return {
                "id": voice_id,
                "name": self.LANGUAGES[voice_id],
                "language": self.LANGUAGES[voice_id],
            }
        return None

    def estimate_duration(self, text: str) -> float:
        """
        Estimate audio duration for text.

        gTTS speaks at approximately 130-150 words per minute.

        Args:
            text: Input text

        Returns:
            Estimated duration in seconds
        """
        words = len(text.split())
        wpm = 120 if self.slow else 140
        return (words / wpm) * 60
