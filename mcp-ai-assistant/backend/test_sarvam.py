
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
    text="Hello! I am Siva Assistant. How can I help you today?",
    model="bulbul:v3",
    language_code="en-IN",
    speaker="shubh",
    pace=1.0,
    speech_sample_rate=24000
)

audio_bytes = base64.b64decode(response.audios[0])

with open("sarvam_english_test.wav", "wb") as file:
    file.write(audio_bytes)

print("English speech generated successfully!")
print("Audio saved as sarvam_english_test.wav")
