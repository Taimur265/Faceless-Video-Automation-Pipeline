"""
Main video generation pipeline orchestrator.
"""

import logging
import shutil
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from .audio.mixer import AudioMixer
from .captions.generator import CaptionGenerator
from .config import Config
from .export.presets import ExportPreset, get_preset
from .media import get_media_client
from .script_parser import Script, ScriptParser
from .tts import get_tts_provider
from .video.composer import VideoComposer

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VideoPipeline:
    """Main orchestrator for the video generation pipeline."""

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize the video pipeline.

        Args:
            config: Configuration object (optional, will load default if not provided)
        """
        self.config = config or Config()

        # Initialize temp directory
        temp_dir = self.config.get("pipeline.temp_dir", "./temp")
        self.temp_dir = Path(temp_dir)
        self.temp_dir.mkdir(parents=True, exist_ok=True)

        # Initialize components (lazy loading)
        self._tts_provider = None
        self._media_client = None
        self._composer = None
        self._caption_generator = None
        self._audio_mixer = None

    @property
    def tts_provider(self):
        """Get or create TTS provider."""
        if self._tts_provider is None:
            provider_name = self.config.get("tts.default_provider", "gtts")
            provider_config = self.config.get(f"tts.{provider_name}", {})

            # Add API key if available
            if provider_name == "elevenlabs":
                api_key = self.config.get("api_keys.elevenlabs")
                if api_key:
                    provider_config["api_key"] = api_key

            self._tts_provider = get_tts_provider(provider_name, **provider_config)

        return self._tts_provider

    @property
    def media_client(self):
        """Get or create media client."""
        if self._media_client is None:
            provider_name = self.config.get("media.default_provider", "pexels")

            # Get API key
            api_key = self.config.get(f"api_keys.{provider_name}")

            self._media_client = get_media_client(
                provider_name,
                api_key=api_key,
                cache_dir=self.config.get("media.cache_dir"),
            )

        return self._media_client

    @property
    def composer(self):
        """Get or create video composer."""
        if self._composer is None:
            video_config = self.config.video_config
            self._composer = VideoComposer(
                resolution=tuple(video_config.get("default_resolution", [1920, 1080])),
                fps=video_config.get("default_fps", 30),
            )

        return self._composer

    @property
    def caption_generator(self):
        """Get or create caption generator."""
        if self._caption_generator is None:
            caption_config = self.config.caption_config
            self._caption_generator = CaptionGenerator(
                font=caption_config.get("font", "Arial-Bold"),
                fontsize=caption_config.get("font_size", 48),
                color=caption_config.get("color", "white"),
                stroke_color=caption_config.get("stroke_color", "black"),
                stroke_width=caption_config.get("stroke_width", 2),
                position=caption_config.get("position", "bottom"),
                max_chars_per_line=caption_config.get("max_chars_per_line", 40),
            )

        return self._caption_generator

    @property
    def audio_mixer(self):
        """Get or create audio mixer."""
        if self._audio_mixer is None:
            audio_config = self.config.audio_config
            self._audio_mixer = AudioMixer(
                voice_volume=audio_config.get("voice_volume", 1.0),
                music_volume=audio_config.get("music_volume", 0.3),
                fade_duration=audio_config.get("fade_duration", 2.0),
                normalize_audio=audio_config.get("normalize", True),
            )

        return self._audio_mixer

    def generate(
        self,
        text: str,
        output_path: Union[str, Path],
        preset: str = "youtube",
        title: Optional[str] = None,
        music_query: Optional[str] = None,
        voice_id: Optional[str] = None,
        add_captions: bool = True,
        **kwargs
    ) -> Path:
        """
        Generate a complete video from text.

        Args:
            text: Input text or script
            output_path: Output video file path
            preset: Export preset name (e.g., 'youtube', 'tiktok')
            title: Video title
            music_query: Search query for background music
            voice_id: TTS voice ID
            add_captions: Whether to add captions
            **kwargs: Additional options

        Returns:
            Path to generated video
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Get export preset
        export_preset = get_preset(preset)

        # Update composer resolution for preset
        self.composer.resolution = export_preset.resolution
        self.composer.fps = export_preset.fps

        logger.info(f"Generating video with preset: {preset}")
        logger.info(f"Resolution: {export_preset.resolution}, FPS: {export_preset.fps}")

        # Parse script
        parser = ScriptParser()
        script = parser.parse(
            text,
            title=title or "Generated Video",
            music_query=music_query,
            voice_id=voice_id,
            **kwargs
        )

        # Generate video from script
        return self.generate_from_script(
            script,
            output_path,
            export_preset,
            add_captions=add_captions,
            **kwargs
        )

    def generate_from_script(
        self,
        script: Script,
        output_path: Union[str, Path],
        preset: Union[str, ExportPreset] = "youtube",
        add_captions: bool = True,
        **kwargs
    ) -> Path:
        """
        Generate video from a parsed Script object.

        Args:
            script: Parsed Script object
            output_path: Output video file path
            preset: Export preset name or object
            add_captions: Whether to add captions
            **kwargs: Additional options

        Returns:
            Path to generated video
        """
        output_path = Path(output_path)

        # Get export preset
        if isinstance(preset, str):
            export_preset = get_preset(preset)
        else:
            export_preset = preset

        # Create work directory
        work_dir = self.temp_dir / f"video_{output_path.stem}"
        work_dir.mkdir(parents=True, exist_ok=True)

        try:
            # Step 1: Generate TTS audio for each scene
            logger.info("Generating TTS audio...")
            scene_audio = self._generate_scene_audio(script, work_dir)

            # Step 2: Download media for each scene
            logger.info("Downloading media...")
            scene_media = self._download_scene_media(script, work_dir, export_preset)

            # Step 3: Create video clips for each scene
            logger.info("Creating video clips...")
            scene_clips = self._create_scene_clips(
                script, scene_audio, scene_media, export_preset
            )

            # Step 4: Concatenate scenes
            logger.info("Concatenating scenes...")
            video = self.composer.concatenate_clips(
                scene_clips,
                transition=self.config.get("video.default_transition", "crossfade"),
                transition_duration=self.config.get("video.transition_duration", 0.5),
            )

            # Step 5: Add background music
            if script.music_query or script.background_music:
                logger.info("Adding background music...")
                music_path = self._get_background_music(script, work_dir)
                if music_path:
                    # Concatenate all voice audio
                    all_voice = [a for a in scene_audio.values() if a]
                    if all_voice:
                        voice_path = work_dir / "combined_voice.mp3"
                        self.audio_mixer.concatenate_audio(all_voice, voice_path)

                        video = self.composer.compose_with_background_music(
                            video,
                            voice_audio=voice_path,
                            music_audio=music_path,
                            voice_volume=self.config.get("audio.voice_volume", 1.0),
                            music_volume=self.config.get("audio.music_volume", 0.3),
                        )

            # Step 6: Add captions
            if add_captions and self.config.get("captions.enabled", True):
                logger.info("Adding captions...")
                video = self._add_captions(script, video, scene_audio)

            # Step 7: Export final video
            logger.info(f"Exporting video to {output_path}...")
            self.composer.export(
                video,
                output_path,
                codec=export_preset.codec,
                audio_codec=export_preset.audio_codec,
                bitrate=export_preset.bitrate,
                audio_bitrate=export_preset.audio_bitrate,
                preset=export_preset.preset,
            )

            logger.info(f"Video generated successfully: {output_path}")

            return output_path

        finally:
            # Cleanup
            if self.config.get("pipeline.cleanup_temp", True):
                shutil.rmtree(work_dir, ignore_errors=True)

    def _generate_scene_audio(
        self,
        script: Script,
        work_dir: Path
    ) -> Dict[int, Path]:
        """Generate TTS audio for each scene."""
        scene_audio = {}

        for i, scene in enumerate(script.scenes):
            if not scene.text:
                continue

            output_path = work_dir / f"scene_{i}_audio.mp3"

            # Get voice settings
            voice_id = (
                scene.voice_settings.get("voice_id") or
                script.voice_id
            )

            kwargs = {}
            if voice_id:
                kwargs["voice_id"] = voice_id

            # Generate audio
            result = self.tts_provider.generate(
                scene.text,
                output_path,
                **kwargs
            )

            scene_audio[i] = result.audio_path

            # Update scene duration based on audio
            if scene.duration is None:
                scene.duration = result.duration

        return scene_audio

    def _download_scene_media(
        self,
        script: Script,
        work_dir: Path,
        preset: ExportPreset
    ) -> Dict[int, Path]:
        """Download media for each scene."""
        scene_media = {}

        # Determine orientation based on preset
        if preset.width > preset.height:
            orientation = "landscape"
        elif preset.width < preset.height:
            orientation = "portrait"
        else:
            orientation = "square"

        for i, scene in enumerate(script.scenes):
            query = scene.media_query or "abstract background"

            try:
                if scene.media_type == "video":
                    # Search for videos
                    videos = self.media_client.search_videos(
                        query,
                        per_page=3,
                        orientation=orientation if hasattr(self.media_client, 'search_videos') else None,
                    )

                    if videos:
                        video_path = self.media_client.download_video(
                            videos[0],
                            work_dir / f"scene_{i}_video.mp4",
                        )
                        scene_media[i] = video_path
                    else:
                        # Fallback to image
                        scene.media_type = "image"

                if scene.media_type == "image":
                    # Search for images
                    if hasattr(self.media_client, 'search_photos'):
                        images = self.media_client.search_photos(
                            query,
                            per_page=3,
                            orientation=orientation,
                        )
                    else:
                        images = self.media_client.search_images(
                            query,
                            per_page=3,
                        )

                    if images:
                        if hasattr(self.media_client, 'download_photo'):
                            image_path = self.media_client.download_photo(
                                images[0],
                                work_dir / f"scene_{i}_image.jpg",
                            )
                        else:
                            image_path = self.media_client.download_image(
                                images[0],
                                work_dir / f"scene_{i}_image.jpg",
                            )
                        scene_media[i] = image_path

            except Exception as e:
                logger.warning(f"Failed to download media for scene {i}: {e}")
                # Will use color clip as fallback

        return scene_media

    def _create_scene_clips(
        self,
        script: Script,
        scene_audio: Dict[int, Path],
        scene_media: Dict[int, Path],
        preset: ExportPreset
    ) -> List:
        """Create video clips for each scene."""
        clips = []

        for i, scene in enumerate(script.scenes):
            # Get duration from audio or scene config
            if i in scene_audio:
                duration = self.audio_mixer.get_audio_duration(scene_audio[i])
            else:
                duration = scene.duration or 5.0

            # Create video clip
            if i in scene_media:
                media_path = scene_media[i]

                if scene.media_type == "video":
                    clip = self.composer.create_clip_from_video(
                        media_path,
                        duration=duration,
                    )
                else:
                    clip = self.composer.create_clip_from_image(
                        media_path,
                        duration=duration,
                        zoom_effect="zoom_in",
                    )
            else:
                # Create color clip as fallback
                clip = self.composer.create_color_clip(
                    duration=duration,
                    color=(30, 30, 30),  # Dark gray
                )

            # Add audio to clip
            if i in scene_audio:
                clip = self.composer.add_audio_to_clip(
                    clip,
                    scene_audio[i],
                    volume=self.config.get("audio.voice_volume", 1.0),
                )

            clips.append(clip)

        return clips

    def _get_background_music(
        self,
        script: Script,
        work_dir: Path
    ) -> Optional[Path]:
        """Get background music for the video."""
        if script.background_music:
            # Use provided music file
            music_path = Path(script.background_music)
            if music_path.exists():
                return music_path

        if script.music_query:
            # Search for music (using video search as proxy)
            try:
                # Note: Most stock APIs don't have music, this is a placeholder
                # In production, you'd integrate a music API
                logger.warning("Background music search not implemented. Skipping.")
                return None
            except Exception as e:
                logger.warning(f"Failed to get background music: {e}")

        return None

    def _add_captions(
        self,
        script: Script,
        video,
        scene_audio: Dict[int, Path]
    ):
        """Add captions to the video."""
        all_captions = []
        current_time = 0

        for i, scene in enumerate(script.scenes):
            if not scene.text:
                continue

            # Get scene duration
            if i in scene_audio:
                duration = self.audio_mixer.get_audio_duration(scene_audio[i])
            else:
                duration = scene.duration or 5.0

            # Generate captions for this scene
            scene_captions = self.caption_generator.generate_captions(
                scene.text,
                duration,
                words_per_caption=6,
            )

            # Adjust timing
            for caption in scene_captions:
                caption.start += current_time
                caption.end += current_time
                all_captions.append(caption)

            current_time += duration

        # Apply captions to video
        if all_captions:
            animation = self.config.get("captions.animation", "fade")
            video = self.caption_generator.apply_captions(video, all_captions, animation)

        return video

    def preview(
        self,
        text: str,
        **kwargs
    ) -> Script:
        """
        Preview the parsed script without generating video.

        Args:
            text: Input text
            **kwargs: Parser options

        Returns:
            Parsed Script object
        """
        parser = ScriptParser()
        return parser.parse(text, **kwargs)

    def list_voices(self) -> List[Dict[str, Any]]:
        """List available TTS voices."""
        return self.tts_provider.get_voices()

    def list_presets(self) -> List[Dict[str, Any]]:
        """List available export presets."""
        from .export.presets import list_presets
        return list_presets()
