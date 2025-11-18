"""
Script parser for converting text prompts into video scenes.
"""

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import nltk
from nltk.tokenize import sent_tokenize


@dataclass
class Scene:
    """Represents a single scene in the video."""

    text: str
    duration: Optional[float] = None
    media_query: Optional[str] = None
    media_type: str = "video"  # video, image
    transition: str = "crossfade"
    voice_settings: Dict[str, Any] = field(default_factory=dict)
    caption_settings: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Script:
    """Represents a complete video script."""

    title: str
    scenes: List[Scene]
    background_music: Optional[str] = None
    music_query: Optional[str] = None
    voice_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ScriptParser:
    """Parser for converting text into structured video scripts."""

    def __init__(self):
        """Initialize the script parser."""
        # Download NLTK data if needed
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt', quiet=True)

        try:
            nltk.data.find('tokenizers/punkt_tab')
        except LookupError:
            nltk.download('punkt_tab', quiet=True)

    def parse(self, text: str, **kwargs) -> Script:
        """
        Parse text into a Script object.

        Supports multiple formats:
        - Plain text (auto-split into scenes)
        - Structured format with scene markers
        - JSON/dict format

        Args:
            text: Input text or script
            **kwargs: Additional options (title, music, voice_id, etc.)

        Returns:
            Parsed Script object
        """
        # Check if it's structured format
        if self._is_structured_format(text):
            return self._parse_structured(text, **kwargs)

        # Parse as plain text
        return self._parse_plain_text(text, **kwargs)

    def _is_structured_format(self, text: str) -> bool:
        """Check if text uses structured scene markers."""
        patterns = [
            r'\[SCENE\s*\d*\]',
            r'---\s*SCENE',
            r'##\s*Scene',
        ]
        return any(re.search(p, text, re.IGNORECASE) for p in patterns)

    def _parse_plain_text(self, text: str, **kwargs) -> Script:
        """
        Parse plain text into scenes.

        Splits text into sentences and groups them into scenes.
        """
        # Get title
        title = kwargs.get('title', 'Untitled Video')

        # Tokenize into sentences
        sentences = sent_tokenize(text.strip())

        # Group sentences into scenes (2-3 sentences per scene typically)
        scenes = []
        current_text = []
        sentences_per_scene = kwargs.get('sentences_per_scene', 2)

        for i, sentence in enumerate(sentences):
            current_text.append(sentence)

            if len(current_text) >= sentences_per_scene or i == len(sentences) - 1:
                scene_text = ' '.join(current_text)

                # Generate media query from scene text
                media_query = self._extract_media_query(scene_text)

                scene = Scene(
                    text=scene_text,
                    media_query=media_query,
                    media_type=kwargs.get('media_type', 'video'),
                    transition=kwargs.get('transition', 'crossfade'),
                )
                scenes.append(scene)
                current_text = []

        return Script(
            title=title,
            scenes=scenes,
            background_music=kwargs.get('background_music'),
            music_query=kwargs.get('music_query'),
            voice_id=kwargs.get('voice_id'),
            metadata=kwargs.get('metadata', {}),
        )

    def _parse_structured(self, text: str, **kwargs) -> Script:
        """
        Parse structured format with scene markers.

        Supported formats:
        [SCENE 1]
        Text for scene 1
        MEDIA: nature landscape
        TRANSITION: fade

        [SCENE 2]
        Text for scene 2
        """
        title = kwargs.get('title', 'Untitled Video')
        scenes = []

        # Split by scene markers
        scene_pattern = r'\[SCENE\s*\d*\]|\-\-\-\s*SCENE|\#\#\s*Scene\s*\d*'
        parts = re.split(scene_pattern, text, flags=re.IGNORECASE)

        for part in parts[1:]:  # Skip content before first scene marker
            if not part.strip():
                continue

            scene = self._parse_scene_block(part.strip(), **kwargs)
            if scene:
                scenes.append(scene)

        return Script(
            title=title,
            scenes=scenes,
            background_music=kwargs.get('background_music'),
            music_query=kwargs.get('music_query'),
            voice_id=kwargs.get('voice_id'),
            metadata=kwargs.get('metadata', {}),
        )

    def _parse_scene_block(self, block: str, **kwargs) -> Optional[Scene]:
        """Parse a single scene block."""
        lines = block.strip().split('\n')

        text_lines = []
        media_query = None
        media_type = kwargs.get('media_type', 'video')
        transition = kwargs.get('transition', 'crossfade')
        duration = None

        for line in lines:
            line = line.strip()

            # Check for metadata lines
            if line.upper().startswith('MEDIA:'):
                media_query = line[6:].strip()
            elif line.upper().startswith('TYPE:'):
                media_type = line[5:].strip().lower()
            elif line.upper().startswith('TRANSITION:'):
                transition = line[11:].strip().lower()
            elif line.upper().startswith('DURATION:'):
                try:
                    duration = float(line[9:].strip())
                except ValueError:
                    pass
            elif line:
                text_lines.append(line)

        if not text_lines:
            return None

        scene_text = ' '.join(text_lines)

        # Generate media query if not specified
        if not media_query:
            media_query = self._extract_media_query(scene_text)

        return Scene(
            text=scene_text,
            duration=duration,
            media_query=media_query,
            media_type=media_type,
            transition=transition,
        )

    def _extract_media_query(self, text: str) -> str:
        """
        Extract relevant keywords from text for media search.

        Uses simple NLP to identify key nouns and concepts.
        """
        # Remove common words and extract key terms
        stop_words = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
            'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'could', 'should', 'may', 'might', 'must', 'shall',
            'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
            'as', 'into', 'through', 'during', 'before', 'after', 'above',
            'below', 'between', 'under', 'again', 'further', 'then', 'once',
            'here', 'there', 'when', 'where', 'why', 'how', 'all', 'each',
            'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
            'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
            'can', 'just', 'don', 'now', 'and', 'but', 'or', 'because',
            'until', 'while', 'this', 'that', 'these', 'those', 'it', 'its',
        }

        # Clean and tokenize
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())

        # Filter out stop words and short words
        keywords = [w for w in words if w not in stop_words and len(w) > 3]

        # Take first few unique keywords
        seen = set()
        unique_keywords = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique_keywords.append(kw)
                if len(unique_keywords) >= 4:
                    break

        return ' '.join(unique_keywords) if unique_keywords else 'abstract background'

    def from_dict(self, data: Dict[str, Any]) -> Script:
        """
        Create a Script from a dictionary.

        Args:
            data: Dictionary with script data

        Returns:
            Script object
        """
        scenes = []
        for scene_data in data.get('scenes', []):
            scene = Scene(
                text=scene_data.get('text', ''),
                duration=scene_data.get('duration'),
                media_query=scene_data.get('media_query'),
                media_type=scene_data.get('media_type', 'video'),
                transition=scene_data.get('transition', 'crossfade'),
                voice_settings=scene_data.get('voice_settings', {}),
                caption_settings=scene_data.get('caption_settings', {}),
            )
            scenes.append(scene)

        return Script(
            title=data.get('title', 'Untitled Video'),
            scenes=scenes,
            background_music=data.get('background_music'),
            music_query=data.get('music_query'),
            voice_id=data.get('voice_id'),
            metadata=data.get('metadata', {}),
        )

    def to_dict(self, script: Script) -> Dict[str, Any]:
        """
        Convert a Script to a dictionary.

        Args:
            script: Script object

        Returns:
            Dictionary representation
        """
        return {
            'title': script.title,
            'scenes': [
                {
                    'text': scene.text,
                    'duration': scene.duration,
                    'media_query': scene.media_query,
                    'media_type': scene.media_type,
                    'transition': scene.transition,
                    'voice_settings': scene.voice_settings,
                    'caption_settings': scene.caption_settings,
                }
                for scene in script.scenes
            ],
            'background_music': script.background_music,
            'music_query': script.music_query,
            'voice_id': script.voice_id,
            'metadata': script.metadata,
        }
