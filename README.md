# Faceless Video Automation Pipeline

A complete solution for generating videos from text prompts without manual editing. Create professional-quality videos with AI-powered automation.

## Features

- **Script-to-Video Generation** - Convert text scripts into fully rendered videos
- **Stock Media Sourcing** - Automatic video/image sourcing from Pexels and Pixabay
- **Text-to-Speech** - Multiple voice options via ElevenLabs or Google TTS
- **Background Music** - Auto-mixing with voice audio
- **Auto-Captioning** - Animated text overlays with multiple styles
- **Platform-Specific Exports** - Presets for YouTube, TikTok, Instagram, and more

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/Faceless-Video-Automation-Pipeline.git
cd Faceless-Video-Automation-Pipeline

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download required NLTK data
python -c "import nltk; nltk.download('punkt')"
```

### 2. Configure API Keys

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` with your API keys:
- **Pexels API Key** (required): Get it at https://www.pexels.com/api/
- **Pixabay API Key** (optional): Get it at https://pixabay.com/api/docs/
- **ElevenLabs API Key** (optional): Get it at https://elevenlabs.io/

### 3. Initialize Project

```bash
python main.py init
```

### 4. Generate Your First Video

```bash
# From text
python main.py generate "Your amazing script goes here" -o output/my_video.mp4

# From file
python main.py generate -f examples/sample_script.txt -o output/video.mp4 -p youtube
```

## Usage

### CLI Commands

```bash
# Generate video
python main.py generate [TEXT] [OPTIONS]

# List export presets
python main.py presets

# List TTS voices
python main.py voices

# Preview script parsing
python main.py preview [TEXT]

# Show configuration
python main.py info

# Initialize project
python main.py init
```

### Generate Command Options

| Option | Description |
|--------|-------------|
| `-f, --file` | Input text file |
| `-o, --output` | Output video path (default: output/video.mp4) |
| `-p, --preset` | Export preset (youtube, tiktok, etc.) |
| `-t, --title` | Video title |
| `--music` | Background music search query |
| `--voice` | TTS voice ID |
| `--no-captions` | Disable auto-captions |
| `-c, --config` | Custom config file |

### Script Format

#### Plain Text
Simply write your script as regular text. It will be automatically split into scenes:

```text
Welcome to our video. This is the introduction.
Next, we'll cover the main topic. This is important information.
Finally, here's the conclusion. Thank you for watching!
```

#### Structured Format
Use scene markers for more control:

```text
[SCENE 1]
Welcome to our video about technology.
MEDIA: modern technology office
TYPE: video

[SCENE 2]
Let's explore the future of AI.
MEDIA: artificial intelligence
TYPE: video
TRANSITION: fade

[SCENE 3]
Thank you for watching!
MEDIA: thank you celebration
TYPE: image
```

### Python API

```python
from src.pipeline import VideoPipeline

# Initialize pipeline
pipeline = VideoPipeline()

# Generate video
pipeline.generate(
    text="Your script here",
    output_path="output/video.mp4",
    preset="youtube",
    title="My Video",
    music_query="upbeat background",
    add_captions=True,
)

# Preview script
script = pipeline.preview("Your script here")
print(f"Scenes: {len(script.scenes)}")

# List voices
voices = pipeline.list_voices()

# List presets
presets = pipeline.list_presets()
```

## Export Presets

| Preset | Resolution | Aspect Ratio | Max Duration |
|--------|------------|--------------|--------------|
| youtube | 1920x1080 | 16:9 | - |
| youtube_shorts | 1080x1920 | 9:16 | 60s |
| tiktok | 1080x1920 | 9:16 | 180s |
| instagram_reels | 1080x1920 | 9:16 | 90s |
| instagram_feed | 1080x1080 | 1:1 | 60s |
| twitter | 1280x720 | 16:9 | 140s |
| facebook | 1920x1080 | 16:9 | - |
| linkedin | 1920x1080 | 16:9 | 600s |

## Configuration

Edit `config.yaml` to customize:

- TTS settings (voice, speed, language)
- Media provider preferences
- Video defaults (resolution, FPS, transitions)
- Caption styling (font, color, position)
- Audio mixing (volumes, fade duration)
- Export settings

## Project Structure

```
Faceless-Video-Automation-Pipeline/
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── pipeline.py         # Main orchestrator
│   ├── script_parser.py    # Text to scenes
│   ├── tts/                # Text-to-speech
│   │   ├── base.py
│   │   ├── elevenlabs.py
│   │   └── gtts.py
│   ├── media/              # Stock media APIs
│   │   ├── pexels.py
│   │   └── pixabay.py
│   ├── video/              # Video composition
│   │   ├── composer.py
│   │   └── effects.py
│   ├── captions/           # Auto-captioning
│   │   └── generator.py
│   ├── audio/              # Audio mixing
│   │   └── mixer.py
│   └── export/             # Export presets
│       └── presets.py
├── examples/               # Example scripts
├── output/                 # Generated videos
├── assets/                 # Fonts, music
├── config.yaml             # Configuration
├── requirements.txt        # Dependencies
└── main.py                 # CLI entry point
```

## Requirements

- Python 3.8+
- FFmpeg (must be installed and in PATH)
- API keys for media providers

### Installing FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
Download from https://ffmpeg.org/download.html and add to PATH.

## Troubleshooting

### "API key required" error
Make sure you've added your API keys to the `.env` file.

### "FFmpeg not found" error
Ensure FFmpeg is installed and accessible in your system PATH.

### Video generation is slow
- Use smaller resolution presets for testing
- Reduce video duration
- Use gTTS instead of ElevenLabs for faster (but lower quality) TTS

### No media found for scene
The pipeline will use a default color background. Try using more specific or common search terms.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - see LICENSE file for details.

## Acknowledgments

- [MoviePy](https://zulko.github.io/moviepy/) - Video editing
- [Pexels](https://www.pexels.com/) - Stock media
- [Pixabay](https://pixabay.com/) - Stock media
- [ElevenLabs](https://elevenlabs.io/) - Text-to-speech
- [gTTS](https://gtts.readthedocs.io/) - Google Text-to-Speech
