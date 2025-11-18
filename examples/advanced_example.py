#!/usr/bin/env python3
"""
Advanced example of using the Video Automation Pipeline.

This example shows advanced features including:
- Custom configuration
- Script parsing
- Multiple preset exports
- Programmatic scene control
"""

from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import Config
from src.pipeline import VideoPipeline
from src.script_parser import ScriptParser, Script, Scene
from src.export.presets import get_preset, list_presets


def example_custom_config():
    """Example with custom configuration."""
    print("\n=== Custom Configuration Example ===\n")

    # Create custom config
    config = Config()

    # Override settings programmatically
    config.set("tts.default_provider", "gtts")
    config.set("tts.gtts.lang", "en")
    config.set("captions.position", "bottom")
    config.set("captions.font_size", 56)

    # Create pipeline with custom config
    pipeline = VideoPipeline(config)

    script = "This video uses custom configuration settings."

    # Preview without generating
    parsed = pipeline.preview(script)
    print(f"Scenes: {len(parsed.scenes)}")
    for i, scene in enumerate(parsed.scenes, 1):
        print(f"  Scene {i}: {scene.text[:50]}...")


def example_programmatic_script():
    """Example with programmatic script creation."""
    print("\n=== Programmatic Script Example ===\n")

    # Create scenes manually
    scenes = [
        Scene(
            text="Welcome to our product showcase.",
            media_query="business presentation",
            media_type="video",
            duration=5.0,
        ),
        Scene(
            text="Our solution helps businesses grow faster.",
            media_query="business growth chart",
            media_type="video",
            duration=6.0,
        ),
        Scene(
            text="Join thousands of satisfied customers today!",
            media_query="happy customers team",
            media_type="video",
            duration=5.0,
        ),
    ]

    # Create script
    script = Script(
        title="Product Showcase",
        scenes=scenes,
        music_query="corporate upbeat",
        metadata={"author": "Video Pipeline", "category": "business"},
    )

    print(f"Title: {script.title}")
    print(f"Scenes: {len(script.scenes)}")

    # To generate video from this script:
    # pipeline = VideoPipeline()
    # pipeline.generate_from_script(script, "output/showcase.mp4", preset="youtube")


def example_multiple_presets():
    """Example generating for multiple platforms."""
    print("\n=== Multiple Platform Export Example ===\n")

    pipeline = VideoPipeline()

    script = """
    This content is optimized for multiple social media platforms.
    Each platform has different requirements for aspect ratio and duration.
    Our pipeline handles all the conversions automatically.
    """

    platforms = ["youtube", "tiktok", "instagram_feed"]

    print("Available presets:")
    for preset_info in list_presets():
        print(f"  - {preset_info['name']}: {preset_info['resolution']} ({preset_info['aspect_ratio']})")

    print(f"\nWould export to: {platforms}")

    # To generate for each platform:
    # for platform in platforms:
    #     output = f"output/video_{platform}.mp4"
    #     pipeline.generate(script, output, preset=platform)


def example_structured_script():
    """Example with structured script format."""
    print("\n=== Structured Script Example ===\n")

    structured_script = """
    [SCENE 1]
    Introduction to machine learning concepts.
    MEDIA: machine learning diagram
    TYPE: video
    DURATION: 5

    [SCENE 2]
    Neural networks mimic the human brain.
    MEDIA: neural network brain
    TYPE: video

    [SCENE 3]
    Deep learning enables complex pattern recognition.
    MEDIA: deep learning visualization
    TYPE: image
    TRANSITION: fade
    """

    parser = ScriptParser()
    script = parser.parse(structured_script, title="ML Introduction")

    print(f"Title: {script.title}")
    print(f"Scenes: {len(script.scenes)}")

    for i, scene in enumerate(script.scenes, 1):
        print(f"\nScene {i}:")
        print(f"  Text: {scene.text[:50]}...")
        print(f"  Media Query: {scene.media_query}")
        print(f"  Type: {scene.media_type}")
        print(f"  Transition: {scene.transition}")


def example_list_resources():
    """Example listing available resources."""
    print("\n=== Available Resources ===\n")

    pipeline = VideoPipeline()

    # List presets
    print("Export Presets:")
    for preset in pipeline.list_presets():
        print(f"  - {preset['name']}: {preset['resolution']}")

    # List voices (requires API key)
    # voices = pipeline.list_voices()
    # print("\nTTS Voices:")
    # for voice in voices[:5]:
    #     print(f"  - {voice['name']}")


def main():
    """Run all examples."""
    print("=" * 50)
    print("Video Automation Pipeline - Advanced Examples")
    print("=" * 50)

    example_custom_config()
    example_programmatic_script()
    example_multiple_presets()
    example_structured_script()
    example_list_resources()

    print("\n" + "=" * 50)
    print("Examples completed!")
    print("=" * 50)


if __name__ == "__main__":
    main()
