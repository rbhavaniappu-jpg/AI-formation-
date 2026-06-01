import argparse
import os
from editor import auto_edit_audio, enhance_audio, remove_fillers_and_silence_ai

def main():
    parser = argparse.ArgumentParser(description="AI Auto Audio Editor - Automatically remove silences, edit with AI, and enhance audio.")
    parser.add_argument("input_file", help="Path to the input audio file.")
    parser.add_argument("output_file", help="Path to save the edited output audio file.")
    parser.add_argument("--ai-edit", action="store_true", help="Use Whisper AI to remove filler words and silences.")
    parser.add_argument("--enhance", action="store_true", help="Apply noise reduction enhancement.")
    parser.add_argument("--min_silence_len", type=int, default=500, help="Minimum length of silence to cut (in ms). Default: 500 (Ignored if --ai-edit is used)")
    parser.add_argument("--silence_thresh", type=int, default=-40, help="Silence threshold (in dBFS). Default: -40 (Ignored if --ai-edit is used)")
    parser.add_argument("--keep_silence", type=int, default=250, help="Amount of silence to keep around cuts (in ms). Default: 250 (Ignored if --ai-edit is used)")
    parser.add_argument("--whisper_model", type=str, default="tiny", help="Whisper model size to use for --ai-edit (e.g., tiny, base, small). Default: tiny")

    args = parser.parse_args()

    print("Starting AI Auto Audio Editor...")

    current_input = args.input_file
    temp_files = []

    try:
        if args.ai_edit:
            print("Running AI Edit...")
            temp_ai_out = f"temp_ai_{os.path.basename(args.output_file)}"
            remove_fillers_and_silence_ai(current_input, temp_ai_out, model_size=args.whisper_model)
            current_input = temp_ai_out
            temp_files.append(temp_ai_out)
        else:
            print("Running Standard Silence Removal...")
            temp_silence_out = f"temp_silence_{os.path.basename(args.output_file)}"
            auto_edit_audio(
                input_path=current_input,
                output_path=temp_silence_out,
                min_silence_len=args.min_silence_len,
                silence_thresh=args.silence_thresh,
                keep_silence=args.keep_silence
            )
            current_input = temp_silence_out
            temp_files.append(temp_silence_out)

        if args.enhance:
            print("Running Audio Enhancement...")
            temp_enhance_out = f"temp_enhance_{os.path.basename(args.output_file)}"
            enhance_audio(current_input, temp_enhance_out)
            current_input = temp_enhance_out
            temp_files.append(temp_enhance_out)

        # Final move
        import shutil
        shutil.move(current_input, args.output_file)
        print(f"Final audio saved to {args.output_file}")

    finally:
        # Cleanup
        for temp_file in temp_files:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except Exception as e:
                    print(f"Failed to remove temp file {temp_file}: {e}")

if __name__ == "__main__":
    main()
