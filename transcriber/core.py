"""Main transcription orchestrator with hybrid YouTube/Whisper approach."""

import os
from typing import Optional, Callable

from .youtube import is_youtube_url, fetch_captions, download_audio, get_video_info
from .audio import is_media_file, extract_audio, get_file_info
from .whisper_transcribe import transcribe_audio, WHISPER_MODELS


class TranscriptionResult:
    """Container for transcription results."""

    def __init__(
        self,
        text: str,
        language: str,
        source: str,
        title: Optional[str] = None,
        segments: Optional[list] = None,
    ):
        self.text = text
        self.language = language
        self.source = source
        self.title = title
        self.segments = segments

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        result = {
            'text': self.text,
            'language': self.language,
            'source': self.source,
        }
        if self.title:
            result['title'] = self.title
        if self.segments:
            result['segments'] = self.segments
        return result

    def format_with_timestamps(self) -> str:
        """Format transcription with timestamps."""
        if not self.segments:
            return self.text

        lines = []
        for seg in self.segments:
            start = _format_time(seg['start'])
            end = _format_time(seg['end'])
            lines.append(f"[{start} --> {end}] {seg['text']}")
        return '\n'.join(lines)


def _format_time(seconds: float) -> str:
    """Format seconds as HH:MM:SS."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def transcribe(
    input_source: str,
    language: Optional[str] = None,
    force_whisper: bool = False,
    whisper_model: str = 'base',
    with_timestamps: bool = False,
    progress_callback: Optional[Callable[[str], None]] = None,
) -> TranscriptionResult:
    """
    Transcribe video or audio from YouTube URL or local file.

    Implements hybrid approach:
    1. For YouTube: Try fetching existing captions first
    2. If no captions or force_whisper: Use Whisper for transcription

    Args:
        input_source: YouTube URL or local file path
        language: Language code (e.g., 'mr' for Marathi). Auto-detect if None.
        force_whisper: Skip YouTube captions and always use Whisper
        whisper_model: Whisper model to use ('tiny', 'base', 'small', 'medium', 'large')
        with_timestamps: Include timestamps in output
        progress_callback: Optional callback for progress updates

    Returns:
        TranscriptionResult object with transcription and metadata
    """
    if progress_callback:
        progress_callback("Analyzing input...")

    # Determine input type
    if is_youtube_url(input_source):
        return _transcribe_youtube(
            input_source,
            language=language,
            force_whisper=force_whisper,
            whisper_model=whisper_model,
            with_timestamps=with_timestamps,
            progress_callback=progress_callback,
        )
    elif os.path.exists(input_source):
        return _transcribe_local(
            input_source,
            language=language,
            whisper_model=whisper_model,
            with_timestamps=with_timestamps,
            progress_callback=progress_callback,
        )
    else:
        raise ValueError(f"Invalid input: '{input_source}' is not a valid YouTube URL or file path")


def _transcribe_youtube(
    url: str,
    language: Optional[str],
    force_whisper: bool,
    whisper_model: str,
    with_timestamps: bool,
    progress_callback: Optional[Callable[[str], None]],
) -> TranscriptionResult:
    """Handle YouTube video transcription."""
    title = None

    # Try to get video info
    try:
        if progress_callback:
            progress_callback("Fetching video information...")
        info = get_video_info(url)
        title = info.get('title')
    except Exception:
        pass

    # Try YouTube captions first (unless force_whisper)
    if not force_whisper:
        if progress_callback:
            progress_callback("Checking for YouTube captions...")

        captions = fetch_captions(url, language)
        if captions:
            if progress_callback:
                progress_callback("Found YouTube captions!")
            return TranscriptionResult(
                text=captions['text'],
                language=captions['language'],
                source=captions['source'],
                title=captions.get('title', title),
            )

        if progress_callback:
            progress_callback("No captions found, falling back to Whisper...")

    # Fall back to Whisper transcription
    if progress_callback:
        progress_callback("Downloading audio from YouTube...")

    audio_info = download_audio(url)
    audio_path = audio_info['audio_path']
    title = title or audio_info.get('title')

    try:
        result = transcribe_audio(
            audio_path,
            language=language,
            model_name=whisper_model,
            with_timestamps=with_timestamps,
            progress_callback=progress_callback,
        )

        return TranscriptionResult(
            text=result['text'],
            language=result['language'],
            source=result['source'],
            title=title,
            segments=result.get('segments'),
        )
    finally:
        # Clean up downloaded audio
        if os.path.exists(audio_path):
            try:
                os.remove(audio_path)
                os.rmdir(os.path.dirname(audio_path))
            except Exception:
                pass


def _transcribe_local(
    file_path: str,
    language: Optional[str],
    whisper_model: str,
    with_timestamps: bool,
    progress_callback: Optional[Callable[[str], None]],
) -> TranscriptionResult:
    """Handle local file transcription."""
    if not is_media_file(file_path):
        raise ValueError(f"Unsupported file format: {file_path}")

    if progress_callback:
        progress_callback("Extracting audio...")

    # Extract audio from video (or use audio file directly)
    audio_path = extract_audio(file_path)

    try:
        result = transcribe_audio(
            audio_path,
            language=language,
            model_name=whisper_model,
            with_timestamps=with_timestamps,
            progress_callback=progress_callback,
        )

        title = os.path.splitext(os.path.basename(file_path))[0]

        return TranscriptionResult(
            text=result['text'],
            language=result['language'],
            source=result['source'],
            title=title,
            segments=result.get('segments'),
        )
    finally:
        # Clean up extracted audio (if it's different from input)
        if audio_path != file_path and os.path.exists(audio_path):
            try:
                os.remove(audio_path)
                os.rmdir(os.path.dirname(audio_path))
            except Exception:
                pass


def get_supported_models() -> list:
    """Return list of supported Whisper models."""
    return WHISPER_MODELS.copy()
