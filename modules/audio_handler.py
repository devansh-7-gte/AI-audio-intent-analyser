import sounddevice as sd
import soundfile as sf
import numpy as np
import tempfile
import os
from pathlib import Path
import subprocess


class AudioHandler:
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self.recording = None

    def record_audio(self, duration=5):
        print(f"Recording for {duration} seconds...")

        try:
            self.recording = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype='float32'
            )
            sd.wait()

            # ✅ FIX: close file properly
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            temp_file.close()

            sf.write(temp_file.name, self.recording, self.sample_rate)

            print(f"Recording saved to: {temp_file.name}")
            return temp_file.name

        except Exception as e:
            print(f"Error during recording: {str(e)}")
            raise

    def save_uploaded_file(self, uploaded_file):
        try:
            suffix = Path(uploaded_file.name).suffix or ".wav"

            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
            temp_file.write(uploaded_file.getbuffer())
            temp_file.close()

            print(f"Uploaded file saved to: {temp_file.name}")

            # ✅ FIX: Convert to proper format using ffmpeg
            converted_path = self.convert_to_wav(temp_file.name)

            return converted_path

        except Exception as e:
            print(f"Error saving uploaded file: {str(e)}")
            raise

    def convert_to_wav(self, input_path):
        """Convert any audio to clean 16kHz mono WAV"""
        output_path = input_path + "_converted.wav"

        command = [
            "ffmpeg",
            "-i", input_path,
            "-ar", "16000",
            "-ac", "1",
            output_path,
            "-y"
        ]

        subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        return output_path

    def get_audio_info(self, audio_path):
        try:
            data, samplerate = sf.read(audio_path)
            duration = len(data) / samplerate

            return {
                'duration': duration,
                'sample_rate': samplerate,
                'channels': data.shape[1] if len(data.shape) > 1 else 1,
                'samples': len(data)
            }
        except Exception as e:
            print(f"Error getting audio info: {str(e)}")
            return None

    @staticmethod
    def list_audio_devices():
        return sd.query_devices()