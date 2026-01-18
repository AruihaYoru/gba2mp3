import numpy as np
from pydub import AudioSegment
from tqdm import tqdm
import os
import sys
import platform

def find_ffmpeg():
    ffmpeg_exe = None
    ffprobe_exe = None
    possible_paths = []

    ffmpeg_env_path = os.environ.get('FFMPEG_PATH')
    if ffmpeg_env_path:
        if os.path.isdir(ffmpeg_env_path):
            possible_paths.append(os.path.join(ffmpeg_env_path, "ffmpeg.exe" if platform.system() == "Windows" else "ffmpeg"))
            possible_paths.append(os.path.join(ffmpeg_env_path, "ffprobe.exe" if platform.system() == "Windows" else "ffprobe"))
        elif os.path.isfile(ffmpeg_env_path):
            if ffmpeg_env_path.lower().endswith("ffmpeg.exe") or ffmpeg_env_path.lower().endswith("ffmpeg"):
                possible_paths.append(ffmpeg_env_path)
                possible_paths.append(ffmpeg_env_path.replace("ffmpeg", "ffprobe"))
            elif ffmpeg_env_path.lower().endswith("ffprobe.exe") or ffmpeg_env_path.lower().endswith("ffprobe"):
                possible_paths.append(ffmpeg_env_path.replace("ffprobe", "ffmpeg"))
                possible_paths.append(ffmpeg_env_path)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    possible_paths.append(os.path.join(script_dir, "ffmpeg.exe" if platform.system() == "Windows" else "ffmpeg"))
    possible_paths.append(os.path.join(script_dir, "ffprobe.exe" if platform.system() == "Windows" else "ffprobe"))

    for i in range(0, len(possible_paths), 2):
        current_ffmpeg = possible_paths[i]
        current_ffprobe = possible_paths[i+1] if (i + 1) < len(possible_paths) else None

        if os.path.isfile(current_ffmpeg) and (current_ffprobe is None or os.path.isfile(current_ffprobe)):
            ffmpeg_exe = current_ffmpeg
            ffprobe_exe = current_ffprobe
            print(f"Found ffmpeg: {ffmpeg_exe}")
            if ffprobe_exe: print(f"Found ffprobe: {ffprobe_exe}")
            break
        elif os.path.isfile(current_ffmpeg):
            ffmpeg_exe = current_ffmpeg
            print(f"Found ffmpeg: {ffmpeg_exe}")
            ffprobe_exe = None
            break

    if not ffmpeg_exe:
        print("\nffmpeg and ffprobe executables not found automatically.")
        print("Please provide the path to the directory containing ffmpeg.exe (or ffmpeg) and ffprobe.exe (or ffprobe).")
        print("Alternatively, set the 'FFMPEG_PATH' environment variable to the directory containing them.")
        while True:
            user_path = input("Enter the directory path for ffmpeg (or press Enter to rely on system PATH): ").strip()
            if not user_path:
                print("Relying on system PATH for ffmpeg/ffprobe.")
                break
            
            ffmpeg_candidate = os.path.join(user_path, "ffmpeg.exe" if platform.system() == "Windows" else "ffmpeg")
            ffprobe_candidate = os.path.join(user_path, "ffprobe.exe" if platform.system() == "Windows" else "ffprobe")

            if os.path.isfile(ffmpeg_candidate) and os.path.isfile(ffprobe_candidate):
                ffmpeg_exe = ffmpeg_candidate
                ffprobe_exe = ffprobe_candidate
                print(f"Using provided ffmpeg: {ffmpeg_exe}")
                print(f"Using provided ffprobe: {ffprobe_exe}")
                break
            elif os.path.isfile(ffmpeg_candidate):
                ffmpeg_exe = ffmpeg_candidate
                print(f"Using provided ffmpeg: {ffmpeg_exe}. ffprobe might be found in system PATH.")
                ffprobe_exe = None
                break
            else:
                print(f"Error: ffmpeg executable not found at '{ffmpeg_candidate}'. Please try again or press Enter.")

    return ffmpeg_exe, ffprobe_exe

ffmpeg_executable, ffprobe_executable = find_ffmpeg()

if ffmpeg_executable:
    AudioSegment.converter = ffmpeg_executable
    if ffprobe_executable:
        AudioSegment.ffprobe = ffprobe_executable
    else:
        print("Warning: ffprobe executable not found. Relying on ffprobe from system PATH.")
else:
    print("ffmpeg executable not found. The script will likely fail if ffmpeg is not in your system PATH.")
    print("Please install ffmpeg and add it to your system PATH, or set the FFMPEG_PATH environment variable.")

def mp3_to_gba_header(input_mp3_file, output_header_file, sample_rate=8000):
    """
    MP3ファイルをGBA互換のsigned char配列ヘッダーファイルに変換します。
    """
    print("\nLoading and processing MP3 file...")
    audio = AudioSegment.from_file(input_mp3_file)
    audio = audio.set_channels(1).set_frame_rate(sample_rate)
    
    samples_float = np.array(audio.get_array_of_samples()).astype(np.float32)
    
    s_min, s_max = samples_float.min(), samples_float.max()
    if s_max == s_min:
        normalized_samples = np.zeros_like(samples_float)
    else:
        normalized_samples = (samples_float - s_min) / (s_max - s_min)
    
    indices = np.clip((normalized_samples * 15), 0, 15).astype(np.int8)
    
    hex_lookup = np.array(list("0123456789ABCDEF"), dtype='U1')
    
    mimi_hex_string = "".join(hex_lookup[indices])
    print("Generated intermediate data (Mimi-Code).")

    gba_samples = []
    print("Converting data to GBA format...")
    for char in tqdm(mimi_hex_string, desc="Converting samples", unit="sample"):
        val = int(char, 16)
        sample_8bit = (val - 8) * 16
        gba_samples.append(str(sample_8bit))

    print(f"\nWriting to header file: {output_header_file}...")
    try:
        with open(output_header_file, "w") as f:
            f.write("// GBA Sound Data generated by converter script\n")
            
            f.write(f"const signed char sound_data[{len(gba_samples)}] __attribute__((aligned(4))) = {{\n")
            
            f.write(", ".join(gba_samples))
            
            f.write("\n};\n")
            f.write(f"const int sound_data_size = {len(gba_samples)};\n")
        
        print(f"Successfully created header file: {output_header_file}")
        print(f"Total samples: {len(gba_samples)}")
        print(f"File size: {os.path.getsize(output_header_file) / 1024:.2f} KB")

    except IOError as e:
        print(f"Error writing to output file {output_header_file}: {e}")
    except Exception as e:
        print(f"An unexpected error occurred during file writing: {e}")

if __name__ == "__main__":
    input_mp3_file = "input.mp3"
    output_header_file = "sound_data.h"
    sample_rate = 8000

    print("--- MP3 to GBA Sound Header Converter ---")
    print(f"Input file:  {input_mp3_file} (fixed)")
    print(f"Output file: {output_header_file} (fixed)")
    print("-" * 40)

    if not os.path.exists(input_mp3_file):
        print(f"Error: Input file '{input_mp3_file}' not found!")
        print(f"Please place an MP3 file named '{input_mp3_file}' in the same directory as this script.")
        sys.exit(1)

    try:
        mp3_to_gba_header(input_mp3_file, output_header_file, sample_rate)
        print("\nConversion process finished successfully.")
    except Exception as e:
        print(f"\nAn unexpected error occurred during the main process: {e}")