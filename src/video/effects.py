"""
Video effects and transitions.
"""

from typing import Tuple

import numpy as np
from moviepy.editor import (
    ColorClip,
    CompositeVideoClip,
    VideoClip,
    concatenate_videoclips,
)


class VideoEffects:
    """Collection of video effects and transitions."""

    @staticmethod
    def crossfade(clip1: VideoClip, clip2: VideoClip, duration: float = 1.0) -> VideoClip:
        """
        Create a crossfade transition between two clips.

        Args:
            clip1: First clip
            clip2: Second clip
            duration: Transition duration in seconds

        Returns:
            Combined clip with crossfade
        """
        # Set crossfade
        clip2 = clip2.crossfadein(duration)
        clip2 = clip2.set_start(clip1.duration - duration)

        return CompositeVideoClip([clip1, clip2])

    @staticmethod
    def fade_in(clip: VideoClip, duration: float = 1.0) -> VideoClip:
        """
        Add fade in effect to clip.

        Args:
            clip: Video clip
            duration: Fade duration

        Returns:
            Clip with fade in
        """
        return clip.fadein(duration)

    @staticmethod
    def fade_out(clip: VideoClip, duration: float = 1.0) -> VideoClip:
        """
        Add fade out effect to clip.

        Args:
            clip: Video clip
            duration: Fade duration

        Returns:
            Clip with fade out
        """
        return clip.fadeout(duration)

    @staticmethod
    def zoom_in(
        clip: VideoClip,
        zoom_factor: float = 1.2,
        duration: float = None
    ) -> VideoClip:
        """
        Apply zoom in effect (Ken Burns style).

        Args:
            clip: Video clip
            zoom_factor: Final zoom level
            duration: Effect duration (default: clip duration)

        Returns:
            Clip with zoom effect
        """
        if duration is None:
            duration = clip.duration

        def zoom_effect(get_frame, t):
            frame = get_frame(t)
            h, w = frame.shape[:2]

            # Calculate current zoom
            progress = t / duration
            current_zoom = 1 + (zoom_factor - 1) * progress

            # Calculate new dimensions
            new_h = int(h / current_zoom)
            new_w = int(w / current_zoom)

            # Calculate crop coordinates
            y1 = (h - new_h) // 2
            x1 = (w - new_w) // 2

            # Crop and resize
            cropped = frame[y1:y1+new_h, x1:x1+new_w]

            # Resize back to original
            from PIL import Image
            img = Image.fromarray(cropped)
            img = img.resize((w, h), Image.Resampling.LANCZOS)

            return np.array(img)

        return clip.fl(zoom_effect)

    @staticmethod
    def zoom_out(
        clip: VideoClip,
        zoom_factor: float = 1.2,
        duration: float = None
    ) -> VideoClip:
        """
        Apply zoom out effect (Ken Burns style).

        Args:
            clip: Video clip
            zoom_factor: Starting zoom level
            duration: Effect duration (default: clip duration)

        Returns:
            Clip with zoom effect
        """
        if duration is None:
            duration = clip.duration

        def zoom_effect(get_frame, t):
            frame = get_frame(t)
            h, w = frame.shape[:2]

            # Calculate current zoom (reverse of zoom_in)
            progress = t / duration
            current_zoom = zoom_factor - (zoom_factor - 1) * progress

            # Calculate new dimensions
            new_h = int(h / current_zoom)
            new_w = int(w / current_zoom)

            # Calculate crop coordinates
            y1 = (h - new_h) // 2
            x1 = (w - new_w) // 2

            # Crop and resize
            cropped = frame[y1:y1+new_h, x1:x1+new_w]

            # Resize back to original
            from PIL import Image
            img = Image.fromarray(cropped)
            img = img.resize((w, h), Image.Resampling.LANCZOS)

            return np.array(img)

        return clip.fl(zoom_effect)

    @staticmethod
    def slide_in(
        clip: VideoClip,
        direction: str = "left",
        duration: float = 0.5
    ) -> VideoClip:
        """
        Slide in transition.

        Args:
            clip: Video clip
            direction: 'left', 'right', 'up', 'down'
            duration: Transition duration

        Returns:
            Clip with slide effect
        """
        w, h = clip.size

        def position(t):
            if t >= duration:
                return (0, 0)

            progress = t / duration

            if direction == "left":
                return (int(w * (1 - progress)), 0)
            elif direction == "right":
                return (int(-w * (1 - progress)), 0)
            elif direction == "up":
                return (0, int(h * (1 - progress)))
            elif direction == "down":
                return (0, int(-h * (1 - progress)))
            else:
                return (0, 0)

        return clip.set_position(position)

    @staticmethod
    def resize_to_fill(
        clip: VideoClip,
        target_size: Tuple[int, int]
    ) -> VideoClip:
        """
        Resize clip to fill target size (crop if needed).

        Args:
            clip: Video clip
            target_size: (width, height)

        Returns:
            Resized and cropped clip
        """
        target_w, target_h = target_size
        target_ratio = target_w / target_h

        clip_w, clip_h = clip.size
        clip_ratio = clip_w / clip_h

        if clip_ratio > target_ratio:
            # Clip is wider, resize by height
            new_h = target_h
            new_w = int(clip_w * (target_h / clip_h))
        else:
            # Clip is taller, resize by width
            new_w = target_w
            new_h = int(clip_h * (target_w / clip_w))

        # Resize
        clip = clip.resize((new_w, new_h))

        # Crop to center
        x1 = (new_w - target_w) // 2
        y1 = (new_h - target_h) // 2

        return clip.crop(x1=x1, y1=y1, width=target_w, height=target_h)

    @staticmethod
    def add_background(
        clip: VideoClip,
        color: Tuple[int, int, int] = (0, 0, 0)
    ) -> VideoClip:
        """
        Add a solid color background behind clip.

        Args:
            clip: Video clip
            color: RGB color tuple

        Returns:
            Clip with background
        """
        bg = ColorClip(clip.size, color=color, duration=clip.duration)
        return CompositeVideoClip([bg, clip])
