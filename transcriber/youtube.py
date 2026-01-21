"""YouTube video download and caption fetching using yt-dlp."""

import os
import re
import tempfile
from typing import Optional
import yt_dlp


def is_youtube_url(url: str) -> bool:
    """Check if the given string is a YouTube URL."""
    youtube_patterns = [
        r'(https?://)?(www\.)?youtube\.com/watch\?v=[\w-]+',
        r'(https?://)?(www\.)?youtu\.be/[\w-]+',
        r'(https?://)?(www\.)?youtube\.com/shorts/[\w-]+',
    ]
    return any(re.match(pattern, url) for pattern in youtube_patterns)


def fetch_captions(url: str, language: Optional[str] = None) -> Optional[dict]:
    """
    Fetch existing captions/subtitles from a YouTube video.

    Args:
        url: YouTube video URL
        language: Preferred language code (e.g., 'mr' for Marathi, 'en' for English)

    Returns:
        Dictionary with 'text', 'language', and 'source' if captions found, None otherwise
    """
    ydl_opts = {
        'skip_download': True,
        'writesubtitles': True,
        'writeautomaticsub': True,
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            # Check for manual subtitles first (higher quality)
            subtitles = info.get('subtitles', {})
            auto_captions = info.get('automatic_captions', {})

            # Priority: manual subs in preferred language > manual subs > auto subs
            caption_source = None
            caption_lang = None

            if language and language in subtitles:
                caption_source = subtitles[language]
                caption_lang = language
                source_type = 'manual'
            elif subtitles:
                # Get first available manual subtitle
                caption_lang = list(subtitles.keys())[0]
                caption_source = subtitles[caption_lang]
                source_type = 'manual'
            elif language and language in auto_captions:
                caption_source = auto_captions[language]
                caption_lang = language
                source_type = 'auto'
            elif auto_captions:
                # Get first available auto caption
                caption_lang = list(auto_captions.keys())[0]
                caption_source = auto_captions[caption_lang]
                source_type = 'auto'

            if caption_source:
                # Download the caption content
                caption_text = _download_caption(url, caption_lang, source_type == 'auto')
                if caption_text:
                    return {
                        'text': caption_text,
                        'language': caption_lang,
                        'source': f'youtube_{source_type}_captions',
                        'title': info.get('title', 'Unknown'),
                    }
    except Exception as e:
        print(f"Error fetching captions: {e}")

    return None


def _download_caption(url: str, language: str, auto: bool = False) -> Optional[str]:
    """Download caption content for a specific language."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_template = os.path.join(tmpdir, '%(id)s.%(ext)s')

        ydl_opts = {
            'skip_download': True,
            'writesubtitles': not auto,
            'writeautomaticsub': auto,
            'subtitleslangs': [language],
            'subtitlesformat': 'vtt',
            'outtmpl': output_template,
            'quiet': True,
            'no_warnings': True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                video_id = info['id']

                # Look for the subtitle file
                for ext in ['vtt', 'srt']:
                    sub_file = os.path.join(tmpdir, f"{video_id}.{language}.{ext}")
                    if os.path.exists(sub_file):
                        with open(sub_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        return _parse_vtt_to_text(content)
        except Exception as e:
            print(f"Error downloading caption: {e}")

    return None


def _parse_vtt_to_text(vtt_content: str) -> str:
    """Parse VTT subtitle content and extract plain text."""
    lines = vtt_content.split('\n')
    text_lines = []

    for line in lines:
        line = line.strip()
        # Skip WebVTT header, timestamps, and empty lines
        if not line or line == 'WEBVTT' or '-->' in line:
            continue
        # Skip style/note blocks
        if line.startswith('NOTE') or line.startswith('STYLE'):
            continue
        # Skip position/alignment tags
        if re.match(r'^\d+$', line):
            continue
        # Remove HTML-like tags
        line = re.sub(r'<[^>]+>', '', line)
        if line:
            text_lines.append(line)

    # Remove duplicate consecutive lines (common in auto-captions)
    unique_lines = []
    for line in text_lines:
        if not unique_lines or line != unique_lines[-1]:
            unique_lines.append(line)

    return '\n'.join(unique_lines)


def download_audio(url: str, output_dir: Optional[str] = None) -> dict:
    """
    Download audio from a YouTube video.

    Args:
        url: YouTube video URL
        output_dir: Directory to save the audio file (uses temp dir if None)

    Returns:
        Dictionary with 'audio_path' and 'title'
    """
    if output_dir is None:
        output_dir = tempfile.mkdtemp()

    output_template = os.path.join(output_dir, '%(id)s.%(ext)s')

    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': output_template,
        'quiet': True,
        'no_warnings': True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        video_id = info['id']
        audio_path = os.path.join(output_dir, f"{video_id}.mp3")

        return {
            'audio_path': audio_path,
            'title': info.get('title', 'Unknown'),
        }


def get_video_info(url: str) -> dict:
    """Get basic video information without downloading."""
    ydl_opts = {
        'skip_download': True,
        'quiet': True,
        'no_warnings': True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return {
            'title': info.get('title', 'Unknown'),
            'duration': info.get('duration', 0),
            'channel': info.get('channel', 'Unknown'),
        }
