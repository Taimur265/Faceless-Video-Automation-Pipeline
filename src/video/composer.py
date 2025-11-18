"""
Video composition engine for assembling final videos.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from moviepy.editor import (
    AudioFileClip,
    ColorClip,
    CompositeAudioClip,
    CompositeVideoClip,
    ImageClip,
    TextClip,
    VideoFileClip,
    concatenate_videoclips,
)

from .effects import VideoEffects


class VideoComposer:
    """Main video composition engine."""

    def __init__(
        self,
        resolution: Tuple[int, int] = (1920, 1080),
        fps: int = 30,
        **kwargs
    ):
        """
        Initialize video composer.

        Args:
            resolution: Output resolution (width, height)
            fps: Frames per second
        """
        self.resolution = resolution
        self.fps = fps
        self.effects = VideoEffects()

    def create_clip_from_video(
        self,
        video_path: Union[str, Path],
        duration: Optional[float] = None,
        start_time: float = 0,
    ) -> VideoFileClip:
        """
        Create a video clip from a file.

        Args:
            video_path: Path to video file
            duration: Clip duration (None for full video)
            start_time: Start time in seconds

        Returns:
            VideoFileClip
        """
        clip = VideoFileClip(str(video_path))

        # Trim to duration
        if duration:
            end_time = min(start_time + duration, clip.duration)
            clip = clip.subclip(start_time, end_time)

        # Resize to fill resolution
        clip = self.effects.resize_to_fill(clip, self.resolution)

        return clip

    def create_clip_from_image(
        self,
        image_path: Union[str, Path],
        duration: float = 5.0,
        zoom_effect: Optional[str] = "zoom_in",
    ) -> ImageClip:
        """
        Create a video clip from an image.

        Args:
            image_path: Path to image file
            duration: Clip duration
            zoom_effect: 'zoom_in', 'zoom_out', or None

        Returns:
            ImageClip with optional Ken Burns effect
        """
        clip = ImageClip(str(image_path), duration=duration)

        # Resize to fill resolution
        clip = self.effects.resize_to_fill(clip, self.resolution)

        # Apply zoom effect
        if zoom_effect == "zoom_in":
            clip = self.effects.zoom_in(clip, zoom_factor=1.1, duration=duration)
        elif zoom_effect == "zoom_out":
            clip = self.effects.zoom_out(clip, zoom_factor=1.1, duration=duration)

        return clip

    def add_audio_to_clip(
        self,
        clip: VideoFileClip,
        audio_path: Union[str, Path],
        volume: float = 1.0,
    ) -> VideoFileClip:
        """
        Add audio to a video clip.

        Args:
            clip: Video clip
            audio_path: Path to audio file
            volume: Audio volume (0-1)

        Returns:
            Clip with audio
        """
        audio = AudioFileClip(str(audio_path))

        # Adjust volume
        audio = audio.volumex(volume)

        # Trim or loop audio to match video duration
        if audio.duration < clip.duration:
            # Loop audio
            n_loops = int(clip.duration / audio.duration) + 1
            audio = audio.loop(n_loops)

        audio = audio.set_duration(clip.duration)

        return clip.set_audio(audio)

    def compose_with_background_music(
        self,
        clip: VideoFileClip,
        voice_audio: Optional[Union[str, Path]] = None,
        music_audio: Optional[Union[str, Path]] = None,
        voice_volume: float = 1.0,
        music_volume: float = 0.3,
        fade_duration: float = 2.0,
    ) -> VideoFileClip:
        """
        Compose video with voice and background music.

        Args:
            clip: Video clip
            voice_audio: Path to voice audio
            music_audio: Path to background music
            voice_volume: Voice volume
            music_volume: Music volume
            fade_duration: Fade in/out duration for music

        Returns:
            Clip with mixed audio
        """
        audio_clips = []

        # Add voice audio
        if voice_audio:
            voice = AudioFileClip(str(voice_audio))
            voice = voice.volumex(voice_volume)

            # Ensure voice fits clip duration
            if voice.duration > clip.duration:
                voice = voice.set_duration(clip.duration)

            audio_clips.append(voice)

        # Add background music
        if music_audio:
            music = AudioFileClip(str(music_audio))
            music = music.volumex(music_volume)

            # Loop if needed
            if music.duration < clip.duration:
                n_loops = int(clip.duration / music.duration) + 1
                music = music.loop(n_loops)

            music = music.set_duration(clip.duration)

            # Add fade in/out
            music = music.audio_fadein(fade_duration)
            music = music.audio_fadeout(fade_duration)

            audio_clips.append(music)

        if audio_clips:
            final_audio = CompositeAudioClip(audio_clips)
            return clip.set_audio(final_audio)

        return clip

    def concatenate_clips(
        self,
        clips: List[VideoFileClip],
        transition: str = "crossfade",
        transition_duration: float = 0.5,
    ) -> VideoFileClip:
        """
        Concatenate multiple clips with transitions.

        Args:
            clips: List of video clips
            transition: Transition type ('crossfade', 'fade', 'none')
            transition_duration: Transition duration

        Returns:
            Concatenated video clip
        """
        if not clips:
            raise ValueError("No clips to concatenate")

        if len(clips) == 1:
            return clips[0]

        if transition == "crossfade":
            # Apply crossfade between clips
            final_clips = []
            for i, clip in enumerate(clips):
                if i == 0:
                    final_clips.append(clip)
                else:
                    # Apply crossfade
                    clip = clip.crossfadein(transition_duration)
                    clip = clip.set_start(
                        sum(c.duration for c in clips[:i]) - transition_duration * i
                    )
                    final_clips.append(clip)

            total_duration = (
                sum(c.duration for c in clips) -
                transition_duration * (len(clips) - 1)
            )

            return CompositeVideoClip(final_clips).set_duration(total_duration)

        elif transition == "fade":
            # Add fade out/in to each clip
            faded_clips = []
            for i, clip in enumerate(clips):
                if i > 0:
                    clip = clip.fadein(transition_duration)
                if i < len(clips) - 1:
                    clip = clip.fadeout(transition_duration)
                faded_clips.append(clip)

            return concatenate_videoclips(faded_clips)

        else:
            # No transition
            return concatenate_videoclips(clips)

    def add_text_overlay(
        self,
        clip: VideoFileClip,
        text: str,
        position: str = "bottom",
        font: str = "Arial-Bold",
        fontsize: int = 48,
        color: str = "white",
        stroke_color: str = "black",
        stroke_width: int = 2,
        start: float = 0,
        duration: Optional[float] = None,
    ) -> VideoFileClip:
        """
        Add text overlay to video.

        Args:
            clip: Video clip
            text: Text to display
            position: 'top', 'center', 'bottom'
            font: Font name
            fontsize: Font size
            color: Text color
            stroke_color: Outline color
            stroke_width: Outline width
            start: Start time for text
            duration: Text duration (None for full clip)

        Returns:
            Clip with text overlay
        """
        # Calculate position
        if position == "top":
            pos = ("center", 50)
        elif position == "center":
            pos = "center"
        else:  # bottom
            pos = ("center", clip.h - 100)

        # Create text clip
        txt = TextClip(
            text,
            fontsize=fontsize,
            color=color,
            font=font,
            stroke_color=stroke_color,
            stroke_width=stroke_width,
            method="caption",
            size=(clip.w - 100, None),
            align="center",
        )

        txt = txt.set_position(pos)
        txt = txt.set_start(start)
        txt = txt.set_duration(duration or clip.duration)

        return CompositeVideoClip([clip, txt])

    def export(
        self,
        clip: VideoFileClip,
        output_path: Union[str, Path],
        codec: str = "libx264",
        audio_codec: str = "aac",
        bitrate: Optional[str] = None,
        audio_bitrate: str = "192k",
        preset: str = "medium",
        **kwargs
    ) -> Path:
        """
        Export video to file.

        Args:
            clip: Video clip to export
            output_path: Output file path
            codec: Video codec
            audio_codec: Audio codec
            bitrate: Video bitrate
            audio_bitrate: Audio bitrate
            preset: Encoding preset

        Returns:
            Path to exported file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Build ffmpeg params
        ffmpeg_params = ["-preset", preset]

        if bitrate:
            ffmpeg_params.extend(["-b:v", bitrate])

        clip.write_videofile(
            str(output_path),
            fps=self.fps,
            codec=codec,
            audio_codec=audio_codec,
            audio_bitrate=audio_bitrate,
            ffmpeg_params=ffmpeg_params,
            **kwargs
        )

        return output_path

    def create_color_clip(
        self,
        duration: float,
        color: Tuple[int, int, int] = (0, 0, 0)
    ) -> ColorClip:
        """
        Create a solid color clip.

        Args:
            duration: Clip duration
            color: RGB color tuple

        Returns:
            ColorClip
        """
        return ColorClip(
            self.resolution,
            color=color,
            duration=duration
        ).set_fps(self.fps)
