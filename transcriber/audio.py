"""Audio extraction from video files using ffmpeg."""

import os
import subprocess
import tempfile
from typing import Optional


SUPPORTED_VIDEO_EXTENSIONS = {'.mp4', '.mkv', '.avi', '.mov', '.webm', '.flv', '.wmv', '.m4v'}
SUPPORTED_AUDIO_EXTENSIONS = {'.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac'}


def is_video_file(path: str) -> bool:
    """Check if the file is a supported video format."""
    _, ext = os.path.splitext(path.lower())
    return ext in SUPPORTED_VIDEO_EXTENSIONS


def is_audio_file(path: str) -> bool:
    """Check if the file is a supported audio format."""
    _, ext = os.path.splitext(path.lower())
    return ext in SUPPORTED_AUDIO_EXTENSIONS


def is_media_file(path: str) -> bool:
    """Check if the file is a supported video or audio format."""
    return is_video_file(path) or is_audio_file(path)


def extract_audio(video_path: str, output_path: Optional[str] = None, format: str = 'mp3') -> str:
    """
    Extract audio from a video file using ffmpeg.

    Args:
        video_path: Path to the video file
        output_path: Path for the output audio file (auto-generated if None)
        format: Output audio format ('mp3' or 'wav')

    Returns:
        Path to the extracted audio file
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")

    # If it's already an audio file, return as-is or convert if needed
    if is_audio_file(video_path):
        if output_path is None:
            return video_path
        # Convert to requested format
        return _convert_audio(video_path, output_path, format)

    if output_path is None:
        # Create a temporary file for the audio
        base_name = os.path.splitext(os.path.basename(video_path))[0]
        temp_dir = tempfile.mkdtemp()
        output_path = os.path.join(temp_dir, f"{base_name}.{format}")

    # Extract audio using ffmpeg
    _run_ffmpeg_extract(video_path, output_path, format)

    return output_path


def _run_ffmpeg_extract(input_path: str, output_path: str, format: str) -> None:
    """Run ffmpeg to extract audio from video."""
    cmd = [
        'ffmpeg',
        '-i', input_path,
        '-vn',  # No video
        '-acodec', 'libmp3lame' if format == 'mp3' else 'pcm_s16le',
        '-ar', '16000',  # 16kHz sample rate (good for Whisper)
        '-ac', '1',  # Mono
        '-y',  # Overwrite output
        output_path
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"ffmpeg failed: {e.stderr}")
    except FileNotFoundError:
        raise RuntimeError("ffmpeg not found. Please install ffmpeg.")


def _convert_audio(input_path: str, output_path: str, format: str) -> str:
    """Convert audio file to a different format."""
    cmd = [
        'ffmpeg',
        '-i', input_path,
        '-acodec', 'libmp3lame' if format == 'mp3' else 'pcm_s16le',
        '-ar', '16000',
        '-ac', '1',
        '-y',
        output_path
    ]

    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Audio conversion failed: {e.stderr}")
    except FileNotFoundError:
        raise RuntimeError("ffmpeg not found. Please install ffmpeg.")

    return output_path


def get_audio_duration(audio_path: str) -> float:
    """Get the duration of an audio file in seconds."""
    cmd = [
        'ffprobe',
        '-v', 'error',
        '-show_entries', 'format=duration',
        '-of', 'default=noprint_wrappers=1:nokey=1',
        audio_path
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    except (subprocess.CalledProcessError, ValueError):
        return 0.0


def get_file_info(path: str) -> dict:
    """Get information about a media file."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    file_name = os.path.basename(path)
    file_size = os.path.getsize(path)
    duration = get_audio_duration(path)

    return {
        'name': file_name,
        'path': path,
        'size_mb': round(file_size / (1024 * 1024), 2),
        'duration': duration,
        'is_video': is_video_file(path),
        'is_audio': is_audio_file(path),
    }
