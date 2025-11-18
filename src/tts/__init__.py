"""
Text-to-Speech modules for voice generation.
"""

from .base import TTSProvider, TTSResult
from .elevenlabs import ElevenLabsTTS
from .gtts import GoogleTTS

__all__ = ["TTSProvider", "TTSResult", "ElevenLabsTTS", "GoogleTTS"]


def get_tts_provider(provider_name: str, **kwargs):
    """
    Factory function to get a TTS provider by name.

    Args:
        provider_name: Name of the provider ('elevenlabs', 'gtts')
        **kwargs: Provider-specific configuration

    Returns:
        TTS provider instance
    """
    providers = {
        'elevenlabs': ElevenLabsTTS,
        'gtts': GoogleTTS,
    }

    provider_class = providers.get(provider_name.lower())
    if not provider_class:
        raise ValueError(f"Unknown TTS provider: {provider_name}")

    return provider_class(**kwargs)
