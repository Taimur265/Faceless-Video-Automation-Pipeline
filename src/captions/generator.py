"""
Caption generator for animated text overlays.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from moviepy.editor import CompositeVideoClip, TextClip, VideoFileClip


@dataclass
class Caption:
    """Represents a single caption segment."""

    text: str
    start: float
    end: float
    style: Dict[str, Any] = None

    @property
    def duration(self) -> float:
        return self.end - self.start


class CaptionGenerator:
    """Generate and animate captions for videos."""

    def __init__(
        self,
        font: str = "Arial-Bold",
        fontsize: int = 48,
        color: str = "white",
        stroke_color: str = "black",
        stroke_width: int = 2,
        position: str = "bottom",
        max_chars_per_line: int = 40,
        **kwargs
    ):
        """
        Initialize caption generator.

        Args:
            font: Font name
            fontsize: Font size
            color: Text color
            stroke_color: Outline color
            stroke_width: Outline width
            position: 'top', 'center', 'bottom'
            max_chars_per_line: Maximum characters per line
        """
        self.font = font
        self.fontsize = fontsize
        self.color = color
        self.stroke_color = stroke_color
        self.stroke_width = stroke_width
        self.position = position
        self.max_chars_per_line = max_chars_per_line

    def generate_captions(
        self,
        text: str,
        audio_duration: float,
        words_per_caption: int = 6,
    ) -> List[Caption]:
        """
        Generate caption segments from text.

        Args:
            text: Full text to caption
            audio_duration: Total audio duration
            words_per_caption: Number of words per caption segment

        Returns:
            List of Caption objects
        """
        # Split text into words
        words = text.split()

        if not words:
            return []

        # Calculate timing
        time_per_word = audio_duration / len(words)

        # Group words into captions
        captions = []
        current_words = []
        start_time = 0

        for i, word in enumerate(words):
            current_words.append(word)

            # Check if we should create a caption
            should_create = (
                len(current_words) >= words_per_caption or
                i == len(words) - 1 or
                word.endswith(('.', '!', '?', ','))
            )

            if should_create:
                caption_text = ' '.join(current_words)
                end_time = (i + 1) * time_per_word

                caption = Caption(
                    text=self._wrap_text(caption_text),
                    start=start_time,
                    end=end_time,
                )
                captions.append(caption)

                current_words = []
                start_time = end_time

        return captions

    def generate_word_by_word(
        self,
        text: str,
        audio_duration: float,
    ) -> List[Caption]:
        """
        Generate captions word by word (karaoke style).

        Args:
            text: Full text
            audio_duration: Total audio duration

        Returns:
            List of Caption objects (one per word)
        """
        words = text.split()

        if not words:
            return []

        time_per_word = audio_duration / len(words)

        captions = []
        for i, word in enumerate(words):
            caption = Caption(
                text=word,
                start=i * time_per_word,
                end=(i + 1) * time_per_word,
            )
            captions.append(caption)

        return captions

    def _wrap_text(self, text: str) -> str:
        """
        Wrap text to fit within max chars per line.

        Args:
            text: Text to wrap

        Returns:
            Wrapped text with newlines
        """
        words = text.split()
        lines = []
        current_line = []
        current_length = 0

        for word in words:
            if current_length + len(word) + 1 > self.max_chars_per_line:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
                current_length = len(word)
            else:
                current_line.append(word)
                current_length += len(word) + 1

        if current_line:
            lines.append(' '.join(current_line))

        return '\n'.join(lines)

    def create_caption_clip(
        self,
        caption: Caption,
        video_size: Tuple[int, int],
        animation: str = "fade",
    ) -> TextClip:
        """
        Create a TextClip for a caption.

        Args:
            caption: Caption object
            video_size: (width, height) of video
            animation: 'fade', 'typewriter', 'bounce', 'none'

        Returns:
            Animated TextClip
        """
        width, height = video_size

        # Calculate position
        if self.position == "top":
            pos = ("center", 50)
        elif self.position == "center":
            pos = "center"
        else:  # bottom
            pos = ("center", height - 150)

        # Get style from caption or use defaults
        style = caption.style or {}

        # Create text clip
        txt = TextClip(
            caption.text,
            fontsize=style.get("fontsize", self.fontsize),
            color=style.get("color", self.color),
            font=style.get("font", self.font),
            stroke_color=style.get("stroke_color", self.stroke_color),
            stroke_width=style.get("stroke_width", self.stroke_width),
            method="caption",
            size=(width - 100, None),
            align="center",
        )

        txt = txt.set_position(pos)
        txt = txt.set_start(caption.start)
        txt = txt.set_duration(caption.duration)

        # Apply animation
        if animation == "fade":
            fade_duration = min(0.2, caption.duration / 4)
            txt = txt.crossfadein(fade_duration)
            txt = txt.crossfadeout(fade_duration)
        elif animation == "typewriter":
            # Typewriter effect using multiple clips
            pass  # Complex implementation
        elif animation == "bounce":
            # Bounce in effect
            txt = txt.crossfadein(0.1)

        return txt

    def apply_captions(
        self,
        video: VideoFileClip,
        captions: List[Caption],
        animation: str = "fade",
    ) -> CompositeVideoClip:
        """
        Apply captions to a video.

        Args:
            video: Video clip
            captions: List of Caption objects
            animation: Animation type

        Returns:
            Video with captions
        """
        # Create caption clips
        caption_clips = [
            self.create_caption_clip(caption, video.size, animation)
            for caption in captions
        ]

        # Composite video with captions
        return CompositeVideoClip([video] + caption_clips)

    def generate_srt(
        self,
        captions: List[Caption],
        output_path: Union[str, Path],
    ) -> Path:
        """
        Generate SRT subtitle file.

        Args:
            captions: List of Caption objects
            output_path: Output file path

        Returns:
            Path to SRT file
        """
        output_path = Path(output_path)

        def format_time(seconds: float) -> str:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            millis = int((seconds % 1) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

        srt_content = []
        for i, caption in enumerate(captions, 1):
            srt_content.append(str(i))
            srt_content.append(f"{format_time(caption.start)} --> {format_time(caption.end)}")
            srt_content.append(caption.text.replace('\n', ' '))
            srt_content.append("")

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(srt_content))

        return output_path

    def generate_vtt(
        self,
        captions: List[Caption],
        output_path: Union[str, Path],
    ) -> Path:
        """
        Generate WebVTT subtitle file.

        Args:
            captions: List of Caption objects
            output_path: Output file path

        Returns:
            Path to VTT file
        """
        output_path = Path(output_path)

        def format_time(seconds: float) -> str:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            millis = int((seconds % 1) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"

        vtt_content = ["WEBVTT", ""]
        for i, caption in enumerate(captions, 1):
            vtt_content.append(str(i))
            vtt_content.append(f"{format_time(caption.start)} --> {format_time(caption.end)}")
            vtt_content.append(caption.text.replace('\n', ' '))
            vtt_content.append("")

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(vtt_content))

        return output_path
