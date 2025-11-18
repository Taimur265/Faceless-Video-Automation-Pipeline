"""
Stock media API clients for sourcing videos and images.
"""

from .pexels import PexelsClient
from .pixabay import PixabayClient

__all__ = ["PexelsClient", "PixabayClient"]


def get_media_client(provider_name: str, **kwargs):
    """
    Factory function to get a media client by name.

    Args:
        provider_name: Name of the provider ('pexels', 'pixabay')
        **kwargs: Provider-specific configuration

    Returns:
        Media client instance
    """
    providers = {
        'pexels': PexelsClient,
        'pixabay': PixabayClient,
    }

    provider_class = providers.get(provider_name.lower())
    if not provider_class:
        raise ValueError(f"Unknown media provider: {provider_name}")

    return provider_class(**kwargs)
