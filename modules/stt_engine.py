import torch
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline
import warnings
warnings.filterwarnings("ignore")


class STTEngine:
    def __init__(self, model_size="base"):
        self.model_size = model_size
        self.pipe = None
        self._load_local_model()

    def get_model_info(self):
        """Get information about the loaded model"""
        return {
            'type': 'Local',
            'model': f'openai/whisper-{self.model_size}',
            'device': 'cuda' if torch.cuda.is_available() else 'cpu'
        }

    def _load_local_model(self):
        try:
            print(f"Loading Whisper {self.model_size} model...")

            device = "cuda:0" if torch.cuda.is_available() else "cpu"
            torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32

            model_id = f"openai/whisper-{self.model_size}"

            model = AutoModelForSpeechSeq2Seq.from_pretrained(
                model_id,
                torch_dtype=torch_dtype,
            )

            model.to(device)

            processor = AutoProcessor.from_pretrained(model_id)

            self.pipe = pipeline(
                "automatic-speech-recognition",
                model=model,
                tokenizer=processor.tokenizer,
                feature_extractor=processor.feature_extractor,
                device=0 if torch.cuda.is_available() else -1
            )

            print(f"Model loaded on {device}")

        except Exception as e:
            print("Error loading model:", e)
            raise

    def transcribe(self, audio_path):
        try:
            result = self.pipe(audio_path)

            return {
                "text": result["text"].strip(),
                "success": True
            }

        except Exception as e:
            return {
                "text": "",
                "success": False,
                "error": str(e)
            }