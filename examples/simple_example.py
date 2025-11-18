#!/usr/bin/env python3
"""
Simple example of using the Video Automation Pipeline.

This example shows the basic usage of generating a video from text.
"""

from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pipeline import VideoPipeline


def main():
    # Initialize the pipeline
    pipeline = VideoPipeline()

    # Simple script
    script = """
    Artificial intelligence is transforming the way we create content.
    With automated video generation, anyone can produce professional videos.
    The future of content creation is here, and it's more accessible than ever.
    Start your journey into AI-powered video production today!
    """

    # Generate video
    output_path = Path("output/simple_example.mp4")

    print("Generating video...")
    print(f"Output: {output_path}")

    result = pipeline.generate(
        text=script,
        output_path=output_path,
        preset="youtube",
        title="AI Content Creation",
        add_captions=True,
    )

    print(f"\nVideo generated successfully!")
    print(f"Saved to: {result}")


if __name__ == "__main__":
    main()
