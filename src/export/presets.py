"""
Platform-specific export presets.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class ExportPreset:
    """Video export preset configuration."""

    name: str
    resolution: Tuple[int, int]
    fps: int
    bitrate: str
    audio_bitrate: str
    codec: str = "libx264"
    audio_codec: str = "aac"
    pixel_format: str = "yuv420p"
    preset: str = "medium"
    profile: str = "high"
    max_duration: Optional[int] = None  # in seconds
    description: str = ""

    @property
    def width(self) -> int:
        return self.resolution[0]

    @property
    def height(self) -> int:
        return self.resolution[1]

    @property
    def aspect_ratio(self) -> str:
        w, h = self.resolution
        from math import gcd
        divisor = gcd(w, h)
        return f"{w // divisor}:{h // divisor}"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "resolution": self.resolution,
            "fps": self.fps,
            "bitrate": self.bitrate,
            "audio_bitrate": self.audio_bitrate,
            "codec": self.codec,
            "audio_codec": self.audio_codec,
            "pixel_format": self.pixel_format,
            "preset": self.preset,
            "profile": self.profile,
            "max_duration": self.max_duration,
            "description": self.description,
        }


# Platform-specific presets
PRESETS = {
    # YouTube
    "youtube": ExportPreset(
        name="youtube",
        resolution=(1920, 1080),
        fps=30,
        bitrate="8M",
        audio_bitrate="192k",
        description="YouTube standard HD (16:9)",
    ),
    "youtube_4k": ExportPreset(
        name="youtube_4k",
        resolution=(3840, 2160),
        fps=30,
        bitrate="35M",
        audio_bitrate="384k",
        description="YouTube 4K UHD",
    ),
    "youtube_shorts": ExportPreset(
        name="youtube_shorts",
        resolution=(1080, 1920),
        fps=30,
        bitrate="6M",
        audio_bitrate="128k",
        max_duration=60,
        description="YouTube Shorts (9:16, max 60s)",
    ),

    # TikTok
    "tiktok": ExportPreset(
        name="tiktok",
        resolution=(1080, 1920),
        fps=30,
        bitrate="6M",
        audio_bitrate="128k",
        max_duration=180,
        description="TikTok vertical video (9:16, max 3min)",
    ),

    # Instagram
    "instagram_reels": ExportPreset(
        name="instagram_reels",
        resolution=(1080, 1920),
        fps=30,
        bitrate="6M",
        audio_bitrate="128k",
        max_duration=90,
        description="Instagram Reels (9:16, max 90s)",
    ),
    "instagram_feed": ExportPreset(
        name="instagram_feed",
        resolution=(1080, 1080),
        fps=30,
        bitrate="5M",
        audio_bitrate="128k",
        max_duration=60,
        description="Instagram Feed square (1:1, max 60s)",
    ),
    "instagram_story": ExportPreset(
        name="instagram_story",
        resolution=(1080, 1920),
        fps=30,
        bitrate="6M",
        audio_bitrate="128k",
        max_duration=15,
        description="Instagram Story (9:16, max 15s)",
    ),

    # Twitter/X
    "twitter": ExportPreset(
        name="twitter",
        resolution=(1280, 720),
        fps=30,
        bitrate="5M",
        audio_bitrate="128k",
        max_duration=140,
        description="Twitter/X video (16:9, max 2:20)",
    ),

    # Facebook
    "facebook": ExportPreset(
        name="facebook",
        resolution=(1920, 1080),
        fps=30,
        bitrate="8M",
        audio_bitrate="192k",
        description="Facebook HD video (16:9)",
    ),
    "facebook_reels": ExportPreset(
        name="facebook_reels",
        resolution=(1080, 1920),
        fps=30,
        bitrate="6M",
        audio_bitrate="128k",
        max_duration=90,
        description="Facebook Reels (9:16, max 90s)",
    ),

    # LinkedIn
    "linkedin": ExportPreset(
        name="linkedin",
        resolution=(1920, 1080),
        fps=30,
        bitrate="8M",
        audio_bitrate="192k",
        max_duration=600,
        description="LinkedIn video (16:9, max 10min)",
    ),

    # Snapchat
    "snapchat": ExportPreset(
        name="snapchat",
        resolution=(1080, 1920),
        fps=30,
        bitrate="6M",
        audio_bitrate="128k",
        max_duration=60,
        description="Snapchat video (9:16, max 60s)",
    ),

    # General presets
    "hd_landscape": ExportPreset(
        name="hd_landscape",
        resolution=(1920, 1080),
        fps=30,
        bitrate="8M",
        audio_bitrate="192k",
        description="General HD landscape (16:9)",
    ),
    "hd_portrait": ExportPreset(
        name="hd_portrait",
        resolution=(1080, 1920),
        fps=30,
        bitrate="6M",
        audio_bitrate="128k",
        description="General HD portrait (9:16)",
    ),
    "hd_square": ExportPreset(
        name="hd_square",
        resolution=(1080, 1080),
        fps=30,
        bitrate="5M",
        audio_bitrate="128k",
        description="General HD square (1:1)",
    ),
}


def get_preset(name: str) -> ExportPreset:
    """
    Get an export preset by name.

    Args:
        name: Preset name

    Returns:
        ExportPreset object

    Raises:
        ValueError: If preset not found
    """
    preset = PRESETS.get(name.lower())
    if not preset:
        available = ", ".join(PRESETS.keys())
        raise ValueError(f"Unknown preset: {name}. Available: {available}")
    return preset


def list_presets() -> List[Dict[str, Any]]:
    """
    List all available presets.

    Returns:
        List of preset information dictionaries
    """
    return [
        {
            "name": preset.name,
            "resolution": f"{preset.width}x{preset.height}",
            "aspect_ratio": preset.aspect_ratio,
            "fps": preset.fps,
            "max_duration": preset.max_duration,
            "description": preset.description,
        }
        for preset in PRESETS.values()
    ]


def create_custom_preset(
    name: str,
    resolution: Tuple[int, int],
    fps: int = 30,
    bitrate: str = "8M",
    audio_bitrate: str = "192k",
    **kwargs
) -> ExportPreset:
    """
    Create a custom export preset.

    Args:
        name: Preset name
        resolution: (width, height)
        fps: Frames per second
        bitrate: Video bitrate
        audio_bitrate: Audio bitrate
        **kwargs: Additional preset options

    Returns:
        Custom ExportPreset object
    """
    return ExportPreset(
        name=name,
        resolution=resolution,
        fps=fps,
        bitrate=bitrate,
        audio_bitrate=audio_bitrate,
        **kwargs
    )
