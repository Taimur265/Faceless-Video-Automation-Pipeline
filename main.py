#!/usr/bin/env python3
"""
Faceless Video Automation Pipeline - Main CLI Entry Point

Generate complete videos from text prompts without manual editing.
"""

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.config import Config
from src.pipeline import VideoPipeline
from src.export.presets import list_presets

console = Console()


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """Faceless Video Automation Pipeline - Generate videos from text."""
    pass


@cli.command()
@click.argument("text", required=False)
@click.option("-f", "--file", type=click.Path(exists=True), help="Input text file")
@click.option("-o", "--output", default="output/video.mp4", help="Output video path")
@click.option("-p", "--preset", default="youtube", help="Export preset (youtube, tiktok, etc.)")
@click.option("-t", "--title", help="Video title")
@click.option("--music", help="Background music search query")
@click.option("--voice", help="TTS voice ID")
@click.option("--no-captions", is_flag=True, help="Disable auto-captions")
@click.option("-c", "--config", type=click.Path(exists=True), help="Custom config file")
def generate(text, file, output, preset, title, music, voice, no_captions, config):
    """Generate a video from text input.

    Examples:

        # Generate from command line text
        python main.py generate "Your script text here" -o output.mp4

        # Generate from file
        python main.py generate -f script.txt -o output.mp4 -p tiktok

        # With all options
        python main.py generate -f script.txt -o video.mp4 -p youtube --music "upbeat" --title "My Video"
    """
    # Get input text
    if file:
        with open(file, 'r') as f:
            text = f.read()
    elif text is None:
        # Read from stdin
        if not sys.stdin.isatty():
            text = sys.stdin.read()
        else:
            console.print("[red]Error: Please provide text input or use -f flag[/red]")
            sys.exit(1)

    if not text.strip():
        console.print("[red]Error: Empty text input[/red]")
        sys.exit(1)

    # Initialize pipeline
    cfg = Config(config) if config else Config()
    pipeline = VideoPipeline(cfg)

    console.print(f"\n[bold blue]Generating video...[/bold blue]")
    console.print(f"Preset: {preset}")
    console.print(f"Output: {output}\n")

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Processing...", total=None)

            result = pipeline.generate(
                text,
                output,
                preset=preset,
                title=title,
                music_query=music,
                voice_id=voice,
                add_captions=not no_captions,
            )

        console.print(f"\n[bold green]Success![/bold green] Video saved to: {result}")

    except Exception as e:
        console.print(f"\n[bold red]Error:[/bold red] {str(e)}")
        sys.exit(1)


@cli.command()
def presets():
    """List available export presets."""
    preset_list = list_presets()

    table = Table(title="Available Export Presets")
    table.add_column("Name", style="cyan")
    table.add_column("Resolution", style="green")
    table.add_column("Aspect", style="yellow")
    table.add_column("FPS", style="blue")
    table.add_column("Max Duration", style="magenta")
    table.add_column("Description")

    for preset in preset_list:
        max_dur = f"{preset['max_duration']}s" if preset['max_duration'] else "-"
        table.add_row(
            preset['name'],
            preset['resolution'],
            preset['aspect_ratio'],
            str(preset['fps']),
            max_dur,
            preset['description'],
        )

    console.print(table)


@cli.command()
@click.option("-c", "--config", type=click.Path(exists=True), help="Custom config file")
def voices(config):
    """List available TTS voices."""
    cfg = Config(config) if config else Config()
    pipeline = VideoPipeline(cfg)

    try:
        voice_list = pipeline.list_voices()

        table = Table(title="Available TTS Voices")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("Language", style="yellow")

        for voice in voice_list[:20]:  # Limit to 20 for display
            table.add_row(
                str(voice.get('id', 'N/A')),
                voice.get('name', 'N/A'),
                voice.get('language', voice.get('labels', {}).get('accent', 'N/A')),
            )

        console.print(table)

        if len(voice_list) > 20:
            console.print(f"\n[dim]Showing 20 of {len(voice_list)} voices[/dim]")

    except Exception as e:
        console.print(f"[red]Error listing voices: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
@click.argument("text", required=False)
@click.option("-f", "--file", type=click.Path(exists=True), help="Input text file")
def preview(text, file):
    """Preview parsed script without generating video.

    Shows how the text will be split into scenes.
    """
    # Get input text
    if file:
        with open(file, 'r') as f:
            text = f.read()
    elif text is None:
        if not sys.stdin.isatty():
            text = sys.stdin.read()
        else:
            console.print("[red]Error: Please provide text input or use -f flag[/red]")
            sys.exit(1)

    if not text.strip():
        console.print("[red]Error: Empty text input[/red]")
        sys.exit(1)

    pipeline = VideoPipeline()
    script = pipeline.preview(text)

    console.print(f"\n[bold]Title:[/bold] {script.title}")
    console.print(f"[bold]Scenes:[/bold] {len(script.scenes)}\n")

    for i, scene in enumerate(script.scenes, 1):
        console.print(f"[bold cyan]Scene {i}:[/bold cyan]")
        console.print(f"  Text: {scene.text[:100]}..." if len(scene.text) > 100 else f"  Text: {scene.text}")
        console.print(f"  Media Query: {scene.media_query}")
        console.print(f"  Type: {scene.media_type}")
        console.print()


@cli.command()
def init():
    """Initialize project with example files."""
    # Create directories
    dirs = ["output", "assets/music", "assets/fonts", "cache", "temp"]
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)

    # Create example script
    example_script = """[SCENE 1]
Welcome to the future of content creation.
MEDIA: futuristic technology
TYPE: video

[SCENE 2]
With AI-powered automation, creating professional videos has never been easier.
MEDIA: artificial intelligence
TYPE: video

[SCENE 3]
Simply provide your script, and watch as your vision comes to life.
MEDIA: creative workspace
TYPE: video

[SCENE 4]
Start creating amazing content today!
MEDIA: success celebration
TYPE: video
"""

    example_path = Path("examples/sample_script.txt")
    example_path.parent.mkdir(parents=True, exist_ok=True)

    with open(example_path, 'w') as f:
        f.write(example_script)

    # Copy .env.example if .env doesn't exist
    env_example = Path(".env.example")
    env_file = Path(".env")

    if env_example.exists() and not env_file.exists():
        import shutil
        shutil.copy(env_example, env_file)
        console.print("[yellow]Created .env file - please add your API keys[/yellow]")

    console.print("[green]Project initialized successfully![/green]")
    console.print("\nCreated:")
    console.print("  - output/")
    console.print("  - assets/music/")
    console.print("  - assets/fonts/")
    console.print("  - cache/")
    console.print("  - temp/")
    console.print("  - examples/sample_script.txt")
    console.print("\nNext steps:")
    console.print("  1. Add your API keys to .env file")
    console.print("  2. Run: python main.py generate -f examples/sample_script.txt")


@cli.command()
@click.option("-c", "--config", type=click.Path(exists=True), help="Custom config file")
def info(config):
    """Show configuration information."""
    cfg = Config(config) if config else Config()

    console.print("\n[bold]Configuration Info[/bold]\n")

    # TTS Info
    tts_provider = cfg.get("tts.default_provider", "gtts")
    console.print(f"[cyan]TTS Provider:[/cyan] {tts_provider}")

    # Media Info
    media_provider = cfg.get("media.default_provider", "pexels")
    console.print(f"[cyan]Media Provider:[/cyan] {media_provider}")

    # API Keys status
    console.print("\n[bold]API Keys Status:[/bold]")

    keys = {
        "ElevenLabs": cfg.get("api_keys.elevenlabs"),
        "Pexels": cfg.get("api_keys.pexels"),
        "Pixabay": cfg.get("api_keys.pixabay"),
    }

    for name, key in keys.items():
        status = "[green]Configured[/green]" if key else "[red]Not set[/red]"
        console.print(f"  {name}: {status}")

    # Video defaults
    console.print("\n[bold]Video Defaults:[/bold]")
    resolution = cfg.get("video.default_resolution", [1920, 1080])
    fps = cfg.get("video.default_fps", 30)
    console.print(f"  Resolution: {resolution[0]}x{resolution[1]}")
    console.print(f"  FPS: {fps}")

    # Caption settings
    console.print("\n[bold]Caption Settings:[/bold]")
    captions_enabled = cfg.get("captions.enabled", True)
    console.print(f"  Enabled: {captions_enabled}")
    console.print(f"  Font: {cfg.get('captions.font', 'Arial-Bold')}")
    console.print(f"  Position: {cfg.get('captions.position', 'bottom')}")


if __name__ == "__main__":
    cli()
