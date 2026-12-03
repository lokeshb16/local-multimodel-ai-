import numpy as np
import sounddevice as sd
import ctranslate2
from faster_whisper import WhisperModel

print("Loading Whisper model...")

try:
    if ctranslate2.get_cuda_device_count() > 0:
        device = "cuda"
        compute_type = "float16"
    else:
        device = "cpu"
        compute_type = "int8"
except Exception:
    device = "cpu"
    compute_type = "int8"

print(f"Running Whisper on: {device} ({compute_type})")
model = WhisperModel("base", device=device, compute_type=compute_type)
print(f"Model loaded successfully on {device}.")

import speech_recognition as sr

# Create a global recognizer and microphone
recognizer = sr.Recognizer()
mic = sr.Microphone()

# Adjust for ambient noise once
with mic as source:
    recognizer.adjust_for_ambient_noise(source)

def listen_and_transcribe(phrase_time_limit: int = 5, timeout: int = None) -> str:
    """
    Listens continuously using speech_recognition until silence is detected.
    """
    with mic as source:
        try:
            # print("\n🎙️ Listening...")
            audio_data = recognizer.listen(source, phrase_time_limit=phrase_time_limit, timeout=timeout)
        except sr.WaitTimeoutError:
            return ""
        except Exception as e:
            return ""
            
    # print("✅ Speech captured. Transcribing...")
    
    # Convert speech_recognition AudioData to 1D float32 numpy array for faster-whisper
    wav_bytes = audio_data.get_raw_data(convert_rate=16000, convert_width=2)
    audio_np = np.frombuffer(wav_bytes, dtype=np.int16)
    audio_float32 = audio_np.astype(np.float32) / 32768.0
    
    # Run transcription
    segments, info = model.transcribe(audio_float32, beam_size=5, language="en")
    text = "".join(segment.text for segment in segments)
    return text.strip()

if __name__ == "__main__":
    print("\n--- Starting STT Engine Test ---")
    try:
        # Give the user a chance to read before immediately recording
        import time
        time.sleep(1)
        
        result = record_and_transcribe(duration=5)
        print(f"\nTranscription Result:\n>>> {result}")
        
    except KeyboardInterrupt:
        print("\nTest cancelled by user.")
    except Exception as e:
        print(f"\nAn error occurred during recording/transcription: {e}")
