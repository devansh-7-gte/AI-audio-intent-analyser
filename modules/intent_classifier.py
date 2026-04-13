import requests
import json


class IntentClassifier:
    """Classify user intent using local Ollama LLM"""

    INTENTS = {
        'create_file': 'Create a new file or folder',
        'write_code': 'Write or generate code to a file',
        'summarize': 'Summarize text or content',
        'general_chat': 'General conversation'
    }

    def __init__(self, ollama_url="http://localhost:11434", model="gemma:2b"):
        self.ollama_url = ollama_url
        self.model = model
        self.api_endpoint = f"{ollama_url}/api/generate"

    # =========================
    # MAIN FUNCTION
    # =========================
    def classify_intent(self, text):
        try:
            prompt = self._build_prompt(text)
            response_text = self._call_ollama(prompt)

            return self._parse_response(response_text, text)

        except Exception as e:
            print("Intent classification error:", e)
            return self._fallback(text)

    # =========================
    # PROMPT
    # =========================
    def _build_prompt(self, text):
        return f"""
You are an intent classifier.

Return ONLY valid JSON.

User input: "{text}"

Classify into one of:
- create_file
- write_code
- summarize
- general_chat

Respond EXACTLY like:
{{
  "intent": "...",
  "confidence": 0.0,
  "parameters": {{}},
  "explanation": "..."
}}
"""

    # =========================
    # OLLAMA CALL
    # =========================
    def _call_ollama(self, prompt):
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        response = requests.post(
            self.api_endpoint,
            json=payload,
            timeout=60
        )

        if response.status_code != 200:
            raise Exception(f"{response.status_code}: {response.text}")

        data = response.json()

        # 🔥 IMPORTANT FIX
        return data.get("response", "").strip()

    # =========================
    # PARSE RESPONSE
    # =========================
    def _parse_response(self, response, original_text):
        try:
            # Clean response (LLMs sometimes add garbage)
            response = response.strip()

            # Find JSON block safely
            start = response.find("{")
            end = response.rfind("}") + 1

            json_str = response[start:end]

            data = json.loads(json_str)

            if data.get("intent") not in self.INTENTS:
                data["intent"] = "general_chat"

            data.setdefault("confidence", 0.7)
            data.setdefault("parameters", {})
            data.setdefault("explanation", "OK")

            data["success"] = True
            data["original_text"] = original_text

            return data

        except Exception as e:
            print("JSON parse failed:", e)
            return self._fallback(original_text)

    # =========================
    # FALLBACK
    # =========================
    def _fallback(self, text):
        text = text.lower()

        if "create" in text and "file" in text:
            intent = "create_file"
        elif "code" in text:
            intent = "write_code"
        elif "summarize" in text:
            intent = "summarize"
        else:
            intent = "general_chat"

        return {
            "intent": intent,
            "confidence": 0.5,
            "parameters": {},
            "explanation": "Fallback used",
            "success": True,
            "original_text": text
        }

    # =========================
    # DEBUG
    # =========================
def check_ollama_status (self):
    """Check if Ollama is running and list models"""
    try:
        response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)

        if response.status_code == 200:
            models = response.json().get("models", [])
            return {
                "running": True,
                "models": [m["name"] for m in models],
                "error": None
            }
        else:
            return {
                "running": False,
                "models": [],
                "error": f"API error: {response.status_code}"
            }

    except Exception as e:
        return {
            "running": False,
            "models": [],
            "error": str(e)
        } 