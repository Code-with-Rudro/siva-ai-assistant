
import os
import base64
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()

api_key = os.getenv("SARVAM_API_KEY")

if not api_key:
    raise ValueError("SARVAM_API_KEY not found in .env")

client = SarvamAI(
    api_subscription_key=api_key
)

response = client.text_to_speech.convert(
    text="నమస్కారం! నేను శివ అసిస్టెంట్‌ని. మీకు ఎలా సహాయం చేయగలను?",
    model="bulbul:v3",
    language_code="te-IN",
    speaker="ratan",
    pace=1.0,
    speech_sample_rate=24000
)

audio_bytes = base64.b64decode(response.audios[0])

with open("sarvam_telugu_test.wav", "wb") as file:
    file.write(audio_bytes)

print("Telugu speech generated successfully!")
print("Audio saved as sarvam_telugu_test.wav")
