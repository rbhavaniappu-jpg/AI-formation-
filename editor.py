import os
from pydub import AudioSegment
from pydub.silence import split_on_silence
import noisereduce as nr
from scipy.io import wavfile
import numpy as np
import whisper
import torch

def auto_edit_audio(input_path, output_path, min_silence_len=500, silence_thresh=-40, keep_silence=250):
    """
    Automatically edits an audio file by removing extended silences.

    Args:
        input_path (str): Path to the input audio file.
        output_path (str): Path to save the edited audio file.
        min_silence_len (int): Minimum length of a silence to be used for a split (in ms).
        silence_thresh (int): Threshold (in dBFS) below which is considered silence.
        keep_silence (int): Amount of silence to leave at the beginning and end of each chunk (in ms).
    """
    print(f"Loading audio from {input_path}...")
    audio = AudioSegment.from_file(input_path)

    print("Detecting and removing silences...")
    chunks = split_on_silence(
        audio,
        min_silence_len=min_silence_len,
        silence_thresh=silence_thresh,
        keep_silence=keep_silence
    )

    if not chunks:
        print("No non-silent chunks found. Saving original audio.")
        edited_audio = audio
    else:
        print(f"Found {len(chunks)} non-silent chunks. Combining...")
        edited_audio = chunks[0]
        for chunk in chunks[1:]:
            edited_audio += chunk

    print(f"Saving edited audio to {output_path}...")
    # Determine export format from file extension
    _, ext = os.path.splitext(output_path)
    format_type = ext.lower().replace('.', '')
    if not format_type:
        format_type = 'wav'  # default to wav if no extension

    edited_audio.export(output_path, format=format_type)
    print("Done!")

def enhance_audio(input_path, output_path):
    """
    Enhances audio by applying noise reduction.

    Args:
        input_path (str): Path to the input audio file.
        output_path (str): Path to save the enhanced audio file.
    """
    print(f"Loading audio for enhancement from {input_path}...")
    audio = AudioSegment.from_file(input_path)

    # Export to a temporary wav file if not already wav, because scipy reads wav
    temp_wav = "temp_enhance_input.wav"
    audio.export(temp_wav, format="wav")

    print("Reading audio data for noise reduction...")
    rate, data = wavfile.read(temp_wav)

    # noisereduce expects floating point or int data, shape: (channels, samples)
    # If stereo, data.shape is (samples, 2). noisereduce expects (2, samples)
    if len(data.shape) == 2:
        data = data.T

    print("Applying noise reduction...")
    reduced_noise = nr.reduce_noise(y=data, sr=rate)

    if len(reduced_noise.shape) == 2:
        reduced_noise = reduced_noise.T

    print(f"Saving enhanced audio to {output_path}...")
    temp_out_wav = "temp_enhance_output.wav"
    wavfile.write(temp_out_wav, rate, reduced_noise)

    # Load back with pydub to save to desired output format
    enhanced_audio = AudioSegment.from_file(temp_out_wav, format="wav")

    _, ext = os.path.splitext(output_path)
    format_type = ext.lower().replace('.', '')
    if not format_type:
        format_type = 'wav'

    enhanced_audio.export(output_path, format=format_type)

    # Cleanup
    if os.path.exists(temp_wav):
        os.remove(temp_wav)
    if os.path.exists(temp_out_wav):
        os.remove(temp_out_wav)

    print("Enhancement Done!")


def remove_fillers_and_silence_ai(input_path, output_path, model_size="tiny"):
    """
    Uses Whisper AI to transcribe audio and remove filler words and silences.

    Args:
        input_path (str): Path to the input audio file.
        output_path (str): Path to save the edited audio file.
        model_size (str): Size of the Whisper model to use.
    """
    print(f"Loading Whisper model '{model_size}'...")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = whisper.load_model(model_size, device=device)

    print(f"Loading audio from {input_path}...")
    audio = AudioSegment.from_file(input_path)

    print("Transcribing audio with word-level timestamps...")
    # Whisper requires 16k Hz wav for accurate transcription
    temp_wav = "temp_whisper_input.wav"
    audio.set_frame_rate(16000).export(temp_wav, format="wav")

    # Run transcription with word timestamps
    result = model.transcribe(temp_wav, word_timestamps=True)

    fillers = {"um", "uh", "like", "you know", "sort of", "kind of"}

    print("Analyzing transcript and determining keep segments...")

    keep_segments = []

    for segment in result['segments']:
        for word in segment['words']:
            text = word['word'].strip().lower()
            # Remove punctuation for comparison
            clean_text = "".join(c for c in text if c.isalpha())
            if clean_text not in fillers and clean_text != "":
                # Keep this word's audio segment
                start_ms = int(word['start'] * 1000)
                end_ms = int(word['end'] * 1000)
                keep_segments.append([start_ms, end_ms])

    if not keep_segments:
         print("Warning: All audio removed or no words detected! Saving original audio.")
         edited_audio = audio
    else:
        # Merge overlapping or contiguous segments
        keep_segments.sort(key=lambda x: x[0])
        merged_segments = [keep_segments[0]]

        for current in keep_segments[1:]:
            previous = merged_segments[-1]
            # Allow a small gap (e.g., up to 200ms) to be merged to preserve natural speech pauses
            if current[0] <= previous[1] + 200:
                previous[1] = max(previous[1], current[1])
            else:
                merged_segments.append(current)

        print(f"Slicing audio into {len(merged_segments)} segments...")

        # Slicing the audio and combining as a list first to avoid O(N^2) memory issues
        audio_chunks = []
        for start_ms, end_ms in merged_segments:
            # Adding a tiny buffer only at the very edges of merged blocks, not individual words
            start_ms = max(0, start_ms - 50)
            end_ms = min(len(audio), end_ms + 50)
            audio_chunks.append(audio[start_ms:end_ms])

        edited_audio = sum(audio_chunks)

    print(f"Saving AI-edited audio to {output_path}...")
    _, ext = os.path.splitext(output_path)
    format_type = ext.lower().replace('.', '')
    if not format_type:
        format_type = 'wav'

    edited_audio.export(output_path, format=format_type)

    if os.path.exists(temp_wav):
        os.remove(temp_wav)

    print("AI Editing Done!")

if __name__ == "__main__":
    # Simple test if run directly
    print("This module provides the auto_edit_audio, enhance_audio, and remove_fillers_and_silence_ai functions.")
