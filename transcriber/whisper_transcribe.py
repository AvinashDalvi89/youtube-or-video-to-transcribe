"""Whisper-based speech-to-text transcription."""

import ssl
import urllib.request

# Workaround for SSL certificate issues (common on macOS)
# Remove this if you have proper SSL certificates configured
ssl._create_default_https_context = ssl._create_unverified_context

from typing import Optional, Callable
import whisper


# Supported languages with their codes
SUPPORTED_LANGUAGES = {
    'en': 'English',
    'mr': 'Marathi',
    'hi': 'Hindi',
    'ta': 'Tamil',
    'te': 'Telugu',
    'gu': 'Gujarati',
    'kn': 'Kannada',
    'ml': 'Malayalam',
    'pa': 'Punjabi',
    'bn': 'Bengali',
    'ur': 'Urdu',
    'es': 'Spanish',
    'fr': 'French',
    'de': 'German',
    'it': 'Italian',
    'pt': 'Portuguese',
    'ru': 'Russian',
    'ja': 'Japanese',
    'ko': 'Korean',
    'zh': 'Chinese',
    'ar': 'Arabic',
}

# Available Whisper models (from smallest to largest)
WHISPER_MODELS = ['tiny', 'base', 'small', 'medium', 'large']


class WhisperTranscriber:
    """Handles transcription using OpenAI Whisper."""

    def __init__(self, model_name: str = 'base'):
        """
        Initialize the Whisper transcriber.

        Args:
            model_name: Whisper model to use ('tiny', 'base', 'small', 'medium', 'large')
        """
        if model_name not in WHISPER_MODELS:
            raise ValueError(f"Invalid model. Choose from: {WHISPER_MODELS}")

        self.model_name = model_name
        self._model = None

    def _load_model(self) -> None:
        """Load the Whisper model (lazy loading)."""
        if self._model is None:
            print(f"Loading Whisper {self.model_name} model...")
            self._model = whisper.load_model(self.model_name)
            print("Model loaded successfully.")

    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        with_timestamps: bool = False,
        progress_callback: Optional[Callable[[str], None]] = None,
    ) -> dict:
        """
        Transcribe audio file using Whisper.

        Args:
            audio_path: Path to the audio file
            language: Language code (e.g., 'mr' for Marathi). Auto-detect if None.
            with_timestamps: Include timestamps in output
            progress_callback: Optional callback for progress updates

        Returns:
            Dictionary with 'text', 'language', 'segments' (if timestamps), and 'source'
        """
        self._load_model()

        if progress_callback:
            progress_callback("Starting transcription...")

        # Prepare transcription options
        options = {
            'fp16': False,  # Use FP32 for better compatibility
            'verbose': False,
        }

        if language:
            if language not in SUPPORTED_LANGUAGES:
                print(f"Warning: Language '{language}' may not be fully supported")
            options['language'] = language

        if progress_callback:
            progress_callback("Transcribing audio...")

        # Run transcription
        result = self._model.transcribe(audio_path, **options)

        if progress_callback:
            progress_callback("Transcription complete!")

        # Build response
        response = {
            'text': result['text'].strip(),
            'language': result.get('language', language or 'unknown'),
            'source': f'whisper_{self.model_name}',
        }

        if with_timestamps:
            response['segments'] = [
                {
                    'start': seg['start'],
                    'end': seg['end'],
                    'text': seg['text'].strip(),
                }
                for seg in result.get('segments', [])
            ]

        return response


def transcribe_audio(
    audio_path: str,
    language: Optional[str] = None,
    model_name: str = 'base',
    with_timestamps: bool = False,
    progress_callback: Optional[Callable[[str], None]] = None,
) -> dict:
    """
    Convenience function to transcribe audio.

    Args:
        audio_path: Path to the audio file
        language: Language code (auto-detect if None)
        model_name: Whisper model to use
        with_timestamps: Include timestamps in output
        progress_callback: Optional callback for progress updates

    Returns:
        Transcription result dictionary
    """
    transcriber = WhisperTranscriber(model_name)
    return transcriber.transcribe(
        audio_path,
        language=language,
        with_timestamps=with_timestamps,
        progress_callback=progress_callback,
    )


def get_language_name(code: str) -> str:
    """Get the full language name from a language code."""
    return SUPPORTED_LANGUAGES.get(code, code)


def list_supported_languages() -> dict:
    """Return the dictionary of supported languages."""
    return SUPPORTED_LANGUAGES.copy()
