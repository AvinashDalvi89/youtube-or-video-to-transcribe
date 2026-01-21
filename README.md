# YouTube to Transcribe

A video transcription tool that transcribes audio from YouTube videos or local media files using OpenAI's Whisper model. Supports 21 languages including Indian languages (Marathi, Hindi, Tamil, Telugu, etc.).

## Features

- **YouTube Integration**: Automatically fetches existing captions or downloads audio for transcription
- **Local File Support**: Transcribe local video and audio files
- **Multi-language Support**: 21 languages with auto-detection capability
- **Dual Interface**: Both CLI and Web UI available
- **Timestamp Support**: Optional timestamps in output
- **Multiple Whisper Models**: Choose from tiny, base, small, medium, or large models

## Quick Installation

**Linux/macOS:**
```bash
curl -fsSL https://raw.githubusercontent.com/AvinashDalvi89/youtube-or-video-to-transcribe/main/install.sh | sh
```

This will automatically:
- Check for Python 3.8+ and pip
- Install FFmpeg (if not present)
- Clone the repository
- Set up virtual environment
- Install all dependencies
- Optionally create a `transcribe` command alias

## Manual Installation

### Prerequisites

- Python 3.8+
- FFmpeg (required for audio extraction)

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
1. Download from https://ffmpeg.org/download.html
2. Extract and add to system PATH

**Verify installation:**
```bash
ffmpeg -version
```

### Setup Steps

**1. Clone the Repository**

```bash
git clone https://github.com/AvinashDalvi89/youtube-or-video-to-transcribe.git
cd youtube-or-video-to-transcribe
```

**2. Create Virtual Environment (Recommended)**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

**3. Install Python Dependencies**

```bash
pip install -r requirements.txt
```

> **Note:** First run will download the Whisper model (~140MB for base model).

## Usage

### Command Line Interface

**Basic usage:**
```bash
python cli.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

**Transcribe local file:**
```bash
python cli.py /path/to/video.mp4
```

**Specify language:**
```bash
python cli.py "https://www.youtube.com/watch?v=VIDEO_ID" --language mr
```

**Save to file with timestamps:**
```bash
python cli.py video.mp4 --output transcript.txt --timestamps
```

**Force Whisper (skip YouTube captions):**
```bash
python cli.py "https://www.youtube.com/watch?v=VIDEO_ID" --force-whisper --model medium
```

**List supported languages:**
```bash
python cli.py --list-languages
```

#### CLI Options

| Option | Description |
|--------|-------------|
| `input` | YouTube URL or local file path (required) |
| `-l, --language` | Language code (e.g., 'mr' for Marathi). Auto-detects if not specified |
| `-o, --output` | Output file path. Prints to stdout if not specified |
| `-m, --model` | Whisper model: tiny, base, small, medium, large (default: base) |
| `--force-whisper` | Skip YouTube captions, always use Whisper |
| `-t, --timestamps` | Include timestamps in output |
| `--list-languages` | List all supported language codes |
| `-q, --quiet` | Suppress progress messages |

### Web Interface

**Start the web server:**
```bash
python web/app.py
```

Open http://localhost:5000 in your browser.

**Web UI Features:**
- Toggle between YouTube URL and file upload
- Language and model selection
- Copy to clipboard and download options
- Supports file uploads up to 500MB

## Docker Setup

To avoid installing FFmpeg locally, use Docker.

### Build the Docker Image

```bash
docker build -t youtube-transcriber .
```

### Run with Docker

**CLI mode:**
```bash
# Transcribe YouTube video
docker run --rm youtube-transcriber "https://www.youtube.com/watch?v=VIDEO_ID"

# With options
docker run --rm youtube-transcriber "https://www.youtube.com/watch?v=VIDEO_ID" --language hi --timestamps
```

**Transcribe local file:**
```bash
docker run --rm -v /path/to/your/files:/data youtube-transcriber /data/video.mp4
```

**Web mode:**
```bash
docker run --rm -p 5000:5000 youtube-transcriber web
```
Then open http://localhost:5000

### Docker Compose (Optional)

Create a `docker-compose.yml`:
```yaml
version: '3.8'
services:
  transcriber:
    build: .
    ports:
      - "5000:5000"
    volumes:
      - ./data:/data
    command: web
```

Run:
```bash
docker-compose up
```

## Supported Languages

| Code | Language | Code | Language |
|------|----------|------|----------|
| en | English | hi | Hindi |
| mr | Marathi | ta | Tamil |
| te | Telugu | gu | Gujarati |
| kn | Kannada | ml | Malayalam |
| pa | Punjabi | bn | Bengali |
| ur | Urdu | es | Spanish |
| fr | French | de | German |
| it | Italian | pt | Portuguese |
| ru | Russian | ja | Japanese |
| ko | Korean | zh | Chinese |
| ar | Arabic | | |

Run `python cli.py --list-languages` to see the complete list.

## Accuracy Disclaimer

> **Important:** Transcription accuracy varies significantly based on audio quality, language, accents, and content type.

### Known Limitations

- **Estimated Accuracy**: Based on testing with Marathi language content, accuracy was approximately **~70%** using the base model
- **Hallucinations**: The model may occasionally generate text that wasn't spoken in the audio
- **Overlapping Speech**: Videos with multiple speakers talking simultaneously may produce inaccurate or mixed transcriptions
- **Background Noise**: Audio with music, sound effects, or ambient noise can reduce accuracy
- **Accents & Dialects**: Regional accents and dialects may not be well recognized

### Tips for Better Results

1. **Use larger models**: The `medium` or `large` models provide better accuracy for non-English languages
2. **Clear audio**: Videos with clear, single-speaker audio produce better results
3. **Specify language**: Use `--language` flag instead of relying on auto-detection
4. **Review output**: Always manually review and edit the transcription for critical use cases

### Accuracy by Language (Unofficial Estimates)

| Language | Estimated Accuracy | Notes |
|----------|-------------------|-------|
| English | ~85-95% | Best supported |
| Hindi | ~70-85% | Good support |
| Marathi | ~60-70% | Moderate support |
| Other Indian languages | ~50-70% | Varies by language |
| European languages | ~80-90% | Generally good |

**Note:** These are unofficial estimates based on limited testing. Actual accuracy depends on audio quality, speaker clarity, and content type. No formal accuracy benchmarks have been conducted.

## Whisper Models

| Model | Size | VRAM | Speed | Accuracy |
|-------|------|------|-------|----------|
| tiny | ~39MB | ~1GB | Fastest | Lowest |
| base | ~74MB | ~1GB | Fast | Good |
| small | ~244MB | ~2GB | Medium | Better |
| medium | ~769MB | ~5GB | Slow | High |
| large | ~1.5GB | ~10GB | Slowest | Best |

## Supported File Formats

**Video:** `.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`, `.flv`, `.wmv`, `.m4v`

**Audio:** `.mp3`, `.wav`, `.m4a`, `.aac`, `.ogg`, `.flac`

## Troubleshooting

### FFmpeg not found
Ensure FFmpeg is installed and available in your PATH:
```bash
which ffmpeg  # Should return a path
```

### SSL Certificate Errors (macOS)
The application includes a workaround for SSL certificate verification issues on macOS.

### Unicode/Encoding Issues
The CLI is configured for UTF-8 output to properly display non-ASCII characters.

### Model Download Issues
First run downloads the Whisper model. Ensure stable internet connection. Models are cached in `~/.cache/whisper/`.

## Project Structure

```
youtube-to-transribe/
├── cli.py                 # CLI entry point
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── README.md             # This file
├── transcriber/          # Core transcription module
│   ├── __init__.py
│   ├── core.py           # Main orchestrator
│   ├── audio.py          # Audio extraction (FFmpeg)
│   ├── youtube.py        # YouTube download & captions
│   └── whisper_transcribe.py  # Whisper integration
└── web/                  # Flask web application
    ├── app.py            # Flask server
    ├── static/
    │   └── style.css
    └── templates/
        └── index.html
```

## License

MIT License
