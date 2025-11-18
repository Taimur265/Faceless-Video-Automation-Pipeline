"""
Audio mixer for combining voice and background music.
"""

from pathlib import Path
from typing import List, Optional, Tuple, Union

from moviepy.editor import (
    AudioFileClip,
    CompositeAudioClip,
    concatenate_audioclips,
)
from pydub import AudioSegment
from pydub.effects import normalize


class AudioMixer:
    """Audio mixing and processing utilities."""

    def __init__(
        self,
        voice_volume: float = 1.0,
        music_volume: float = 0.3,
        fade_duration: float = 2.0,
        normalize_audio: bool = True,
        **kwargs
    ):
        """
        Initialize audio mixer.

        Args:
            voice_volume: Voice audio volume (0-1)
            music_volume: Background music volume (0-1)
            fade_duration: Fade in/out duration in seconds
            normalize_audio: Whether to normalize audio levels
        """
        self.voice_volume = voice_volume
        self.music_volume = music_volume
        self.fade_duration = fade_duration
        self.normalize_audio = normalize_audio

    def mix_audio(
        self,
        voice_path: Union[str, Path],
        music_path: Optional[Union[str, Path]] = None,
        output_path: Union[str, Path] = None,
        voice_volume: Optional[float] = None,
        music_volume: Optional[float] = None,
    ) -> Path:
        """
        Mix voice audio with background music.

        Args:
            voice_path: Path to voice audio file
            music_path: Path to background music (optional)
            output_path: Output file path
            voice_volume: Override default voice volume
            music_volume: Override default music volume

        Returns:
            Path to mixed audio file
        """
        voice_path = Path(voice_path)

        if output_path is None:
            output_path = voice_path.parent / f"{voice_path.stem}_mixed.mp3"
        else:
            output_path = Path(output_path)

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Load voice audio
        voice = AudioSegment.from_file(voice_path)

        # Normalize if enabled
        if self.normalize_audio:
            voice = normalize(voice)

        # Apply voice volume
        vol = voice_volume if voice_volume is not None else self.voice_volume
        voice = voice + (20 * (vol - 1))  # Convert to dB adjustment

        if music_path:
            # Load music
            music = AudioSegment.from_file(music_path)

            # Loop music if shorter than voice
            if len(music) < len(voice):
                loops = (len(voice) // len(music)) + 1
                music = music * loops

            # Trim music to voice length
            music = music[:len(voice)]

            # Normalize music
            if self.normalize_audio:
                music = normalize(music)

            # Apply music volume
            vol = music_volume if music_volume is not None else self.music_volume
            music = music + (20 * (vol - 1))

            # Apply fade in/out to music
            fade_ms = int(self.fade_duration * 1000)
            music = music.fade_in(fade_ms).fade_out(fade_ms)

            # Mix voice and music
            mixed = voice.overlay(music)
        else:
            mixed = voice

        # Export
        mixed.export(output_path, format="mp3")

        return output_path

    def concatenate_audio(
        self,
        audio_paths: List[Union[str, Path]],
        output_path: Union[str, Path],
        crossfade: float = 0.0,
    ) -> Path:
        """
        Concatenate multiple audio files.

        Args:
            audio_paths: List of audio file paths
            output_path: Output file path
            crossfade: Crossfade duration between clips

        Returns:
            Path to concatenated audio
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if not audio_paths:
            raise ValueError("No audio files to concatenate")

        # Load first segment
        combined = AudioSegment.from_file(audio_paths[0])

        # Append remaining segments
        for path in audio_paths[1:]:
            segment = AudioSegment.from_file(path)

            if crossfade > 0:
                combined = combined.append(segment, crossfade=int(crossfade * 1000))
            else:
                combined = combined + segment

        # Export
        combined.export(output_path, format="mp3")

        return output_path

    def get_audio_duration(self, audio_path: Union[str, Path]) -> float:
        """
        Get duration of an audio file in seconds.

        Args:
            audio_path: Path to audio file

        Returns:
            Duration in seconds
        """
        audio = AudioSegment.from_file(audio_path)
        return len(audio) / 1000.0

    def trim_audio(
        self,
        audio_path: Union[str, Path],
        output_path: Union[str, Path],
        start: float = 0,
        end: Optional[float] = None,
    ) -> Path:
        """
        Trim audio file.

        Args:
            audio_path: Input audio path
            output_path: Output audio path
            start: Start time in seconds
            end: End time in seconds (None for end of file)

        Returns:
            Path to trimmed audio
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        audio = AudioSegment.from_file(audio_path)

        start_ms = int(start * 1000)
        end_ms = int(end * 1000) if end else len(audio)

        trimmed = audio[start_ms:end_ms]
        trimmed.export(output_path, format="mp3")

        return output_path

    def adjust_volume(
        self,
        audio_path: Union[str, Path],
        output_path: Union[str, Path],
        volume: float = 1.0,
    ) -> Path:
        """
        Adjust audio volume.

        Args:
            audio_path: Input audio path
            output_path: Output audio path
            volume: Volume multiplier (1.0 = no change)

        Returns:
            Path to adjusted audio
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        audio = AudioSegment.from_file(audio_path)

        # Convert volume to dB
        db_change = 20 * (volume - 1)
        adjusted = audio + db_change

        adjusted.export(output_path, format="mp3")

        return output_path

    def add_silence(
        self,
        audio_path: Union[str, Path],
        output_path: Union[str, Path],
        start_silence: float = 0,
        end_silence: float = 0,
    ) -> Path:
        """
        Add silence to beginning and/or end of audio.

        Args:
            audio_path: Input audio path
            output_path: Output audio path
            start_silence: Silence duration at start (seconds)
            end_silence: Silence duration at end (seconds)

        Returns:
            Path to modified audio
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        audio = AudioSegment.from_file(audio_path)

        # Add silence
        if start_silence > 0:
            silence = AudioSegment.silent(duration=int(start_silence * 1000))
            audio = silence + audio

        if end_silence > 0:
            silence = AudioSegment.silent(duration=int(end_silence * 1000))
            audio = audio + silence

        audio.export(output_path, format="mp3")

        return output_path

    def create_moviepy_audio(
        self,
        voice_path: Union[str, Path],
        music_path: Optional[Union[str, Path]] = None,
        duration: Optional[float] = None,
        voice_volume: Optional[float] = None,
        music_volume: Optional[float] = None,
    ) -> CompositeAudioClip:
        """
        Create a MoviePy CompositeAudioClip.

        Args:
            voice_path: Path to voice audio
            music_path: Path to background music
            duration: Target duration
            voice_volume: Voice volume
            music_volume: Music volume

        Returns:
            CompositeAudioClip
        """
        clips = []

        # Load voice
        voice = AudioFileClip(str(voice_path))
        vol = voice_volume if voice_volume is not None else self.voice_volume
        voice = voice.volumex(vol)
        clips.append(voice)

        # Get target duration
        if duration is None:
            duration = voice.duration

        # Load and process music
        if music_path:
            music = AudioFileClip(str(music_path))

            # Loop if needed
            if music.duration < duration:
                loops = int(duration / music.duration) + 1
                music = music.loop(loops)

            music = music.set_duration(duration)

            # Apply volume and fades
            vol = music_volume if music_volume is not None else self.music_volume
            music = music.volumex(vol)
            music = music.audio_fadein(self.fade_duration)
            music = music.audio_fadeout(self.fade_duration)

            clips.append(music)

        return CompositeAudioClip(clips)
