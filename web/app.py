"""Flask web application for video transcription."""

import os
import sys
import tempfile
import uuid
from flask import Flask, render_template, request, jsonify, send_file

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from transcriber import transcribe
from transcriber.whisper_transcribe import list_supported_languages, WHISPER_MODELS
from transcriber.youtube import is_youtube_url
from transcriber.audio import is_media_file, SUPPORTED_VIDEO_EXTENSIONS, SUPPORTED_AUDIO_EXTENSIONS

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max upload

# Store for tracking transcription jobs
transcription_jobs = {}


@app.route('/')
def index():
    """Render the main page."""
    languages = list_supported_languages()
    return render_template(
        'index.html',
        languages=languages,
        models=WHISPER_MODELS,
        video_extensions=list(SUPPORTED_VIDEO_EXTENSIONS),
        audio_extensions=list(SUPPORTED_AUDIO_EXTENSIONS),
    )


@app.route('/transcribe', methods=['POST'])
def transcribe_video():
    """Handle transcription requests."""
    try:
        # Get parameters
        input_type = request.form.get('input_type', 'url')
        language = request.form.get('language') or None
        model = request.form.get('model', 'base')
        force_whisper = request.form.get('force_whisper') == 'true'
        timestamps = request.form.get('timestamps') == 'true'

        if input_type == 'url':
            # YouTube URL
            url = request.form.get('url', '').strip()
            if not url:
                return jsonify({'error': 'No URL provided'}), 400
            if not is_youtube_url(url):
                return jsonify({'error': 'Invalid YouTube URL'}), 400
            input_source = url

        else:
            # File upload
            if 'file' not in request.files:
                return jsonify({'error': 'No file uploaded'}), 400

            file = request.files['file']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400

            # Save uploaded file temporarily
            temp_dir = tempfile.mkdtemp()
            file_path = os.path.join(temp_dir, file.filename)
            file.save(file_path)

            if not is_media_file(file_path):
                os.remove(file_path)
                os.rmdir(temp_dir)
                return jsonify({'error': 'Unsupported file format'}), 400

            input_source = file_path

        # Run transcription
        result = transcribe(
            input_source,
            language=language,
            force_whisper=force_whisper,
            whisper_model=model,
            with_timestamps=timestamps,
        )

        # Clean up uploaded file
        if input_type == 'file' and os.path.exists(input_source):
            try:
                os.remove(input_source)
                os.rmdir(os.path.dirname(input_source))
            except Exception:
                pass

        # Format response
        response_data = {
            'success': True,
            'title': result.title,
            'language': result.language,
            'source': result.source,
            'text': result.text,
        }

        if timestamps and result.segments:
            response_data['formatted_text'] = result.format_with_timestamps()
            response_data['segments'] = result.segments

        return jsonify(response_data)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/download', methods=['POST'])
def download_transcript():
    """Download transcription as a text file."""
    try:
        data = request.get_json()
        text = data.get('text', '')
        title = data.get('title', 'transcript')
        language = data.get('language', 'unknown')
        source = data.get('source', 'unknown')

        # Create header
        content = f"# Title: {title}\n# Language: {language}\n# Source: {source}\n\n{text}"

        # Create temporary file
        temp_dir = tempfile.mkdtemp()
        filename = f"{title.replace(' ', '_')[:50]}_transcript.txt"
        filepath = os.path.join(temp_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='text/plain'
        )

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/languages')
def get_languages():
    """Return list of supported languages."""
    return jsonify(list_supported_languages())


@app.route('/models')
def get_models():
    """Return list of available Whisper models."""
    return jsonify({
        'models': WHISPER_MODELS,
        'descriptions': {
            'tiny': 'Fastest, least accurate (~1GB VRAM)',
            'base': 'Good balance of speed and accuracy (~1GB VRAM)',
            'small': 'Better accuracy, slower (~2GB VRAM)',
            'medium': 'High accuracy (~5GB VRAM)',
            'large': 'Best accuracy, slowest (~10GB VRAM)',
        }
    })


if __name__ == '__main__':
    print("Starting Video Transcription Web App...")
    print("Open http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5000)
