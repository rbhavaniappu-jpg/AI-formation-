# AI Auto Audio Editor

An AI-powered command-line tool that automatically edits audio files by removing extended silences, stripping filler words ("um", "uh") using OpenAI's Whisper, and enhancing the audio by reducing background noise.

## Installation

1. **Clone the repository:**
   ```bash
   git clone <your-repository-url>
   cd AI-formation-
   ```

2. **Install system dependencies (FFmpeg):**
   The tool relies on `ffmpeg` to process audio files.
   - **Ubuntu/Debian:**
     ```bash
     sudo apt-get update && sudo apt-get install -y ffmpeg
     ```
   - **macOS:**
     ```bash
     brew install ffmpeg
     ```
   - **Windows:** Download from [FFmpeg official site](https://ffmpeg.org/download.html) and add it to your system PATH.

3. **Install Python dependencies:**
   It is recommended to use a virtual environment.
   ```bash
   pip install -r requirements.txt
   ```

## Usage

You can use the editor via the command-line interface `cli.py`.

### Basic Silence Removal
Automatically detect and remove large chunks of silence from your audio:
```bash
python cli.py input.mp3 output.wav
```

### AI-Based Filler Word Removal
Use the `--ai-edit` flag to run OpenAI's Whisper model. It transcribes the audio, detects filler words like "um" and "uh", and reconstructs the audio segment to remove them alongside long silences:
```bash
python cli.py input.wav output.wav --ai-edit
```
*(You can also specify a Whisper model size using `--whisper_model`, e.g., `--whisper_model base` or `--whisper_model small`. The default is `tiny`.)*

### Audio Enhancement (Noise Reduction)
Use the `--enhance` flag to apply background noise reduction to your audio file:
```bash
python cli.py input.wav output.wav --enhance
```

### Combine Features
You can run both AI editing and audio enhancement simultaneously:
```bash
python cli.py input.wav output.wav --ai-edit --enhance
```
