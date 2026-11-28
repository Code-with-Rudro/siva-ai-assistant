
import os
import base64
from io import BytesIO
from typing import Literal


import uuid

from document_processor import extract_document
from document_rag import (
    initialize_document_collection,
    store_document,
    search_document
)
from agent import run_agent, run_document_agent


from dotenv import load_dotenv
from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from sarvamai import SarvamAI
from agent import run_agent


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()


# ==========================================
# INITIALIZE FASTAPI
# ==========================================

app = FastAPI(
    title="MCP AI Assistant API",
    description="AI Assistant powered by Ollama, MCP, Qdrant and Sarvam AI",
    version="1.4.0"
)
# Separate conversation histories
conversation_sessions = {}
document_conversation_sessions = {}

# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



# ==========================================
# REQUEST MODELS
# ==========================================

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2500)
    language: Literal["en", "te", "hi"]
    pace: float = Field(default=1.0, ge=0.5, le=2.0)


class DocumentChatRequest(BaseModel):
    message: str
    session_id: str = "default"



# ==========================================
# DOCUMENT UPLOAD ENDPOINT
# ==========================================

@app.post("/upload-document")
async def upload_document(
    chat_id: str = Form(...),
    file: UploadFile = File(...)
):
    if not chat_id.strip() or len(chat_id) > 200:
        raise HTTPException(
            status_code=400,
            detail="Invalid chat ID."
        )

    filename = file.filename or "document"

    file_bytes = await file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded document is empty."
        )

    if len(file_bytes) > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Document must be smaller than 20 MB."
        )

    try:
        pages = extract_document(filename, file_bytes)

        document_id = str(uuid.uuid4())

        initialize_document_collection()

        result = await store_document(
            chat_id=chat_id,
            document_id=document_id,
            filename=filename,
            pages=pages
        )

        return {
            "message": "Document uploaded successfully!",
            "chat_id": chat_id,
            "pages_processed": len(pages),
            **result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print("DOCUMENT UPLOAD ERROR:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Document processing failed."
        )

    finally:
        await file.close()


# ==========================================
# DOCUMENT CHAT ENDPOINT
# ==========================================

@app.post("/document-chat")
async def document_chat(request: DocumentChatRequest):

    try:
        history = document_conversation_sessions.setdefault(
    request.session_id,
    []
)

        # Retrieve relevant document chunks.
        chunks = await search_document(
            query=request.message,
            chat_id=request.session_id,
            limit=5
        )

        # Generate an answer using document context and history.
        response = await run_document_agent(
            user_message=request.message,
            history=history,
            document_chunks=chunks
        )

        # Save the latest conversation messages.
        history.append({
            "role": "user",
            "content": request.message
        })

        history.append({
            "role": "assistant",
            "content": response
        })

        return {
            "session_id": request.session_id,
            "message": request.message,
            "response": response,
            "sources": [
                {
                    "filename": chunk["filename"],
                    "page": chunk["page"]
                }
                for chunk in chunks
            ]
        }

    except Exception as error:
        print("DOCUMENT CHAT ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Document question processing failed."
        )


# ==========================================
# HELPER: ROMAN TO NATIVE SCRIPT
# ==========================================

def convert_to_native_script(
    client: SarvamAI,
    text: str,
    language: str
):
    """
    Convert Romanized Telugu/Hindi into native script
    using Sarvam Transliteration API.
    """

    target_language_codes = {
        "te": "te-IN",
        "hi": "hi-IN",
    }

    target_language = target_language_codes[language]

    converted_chunks = []

    chunks = split_text(text)

    for chunk in chunks:

        response = client.text.transliterate(
            input=chunk,

            # Romanized input is supplied in English characters.
            source_language_code="en-IN",

            # Convert into the requested Indian language script.
            target_language_code=target_language,

            spoken_form=True,
            numerals_format="international",
        )

        converted_text = (
            response.transliterated_text or ""
        ).strip()

        if not converted_text:
            raise ValueError(
                "Sarvam transliteration returned empty text."
            )

        converted_chunks.append(converted_text)

    return " ".join(converted_chunks)


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/")
async def root():

    return {
        "message": "MCP AI Assistant API is running!",
        "status": "online"
    }


# ==========================================
# HEALTH ENDPOINT
# ==========================================

@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "service": "MCP AI Assistant"
    }


# ==========================================
# CHAT ENDPOINT
# ==========================================

@app.post("/chat")
async def chat(request: ChatRequest):

    history = conversation_sessions.setdefault(
        request.session_id,
        []
    )

    response = await run_agent(
        request.message,
        history
    )

    history.append({
        "role": "user",
        "content": request.message
    })

    history.append({
        "role": "assistant",
        "content": response
    })

    return {
        "session_id": request.session_id,
        "message": request.message,
        "response": response
    }


# ==========================================
# TEXT TO SPEECH ENDPOINT
# ==========================================

@app.post("/tts")
def text_to_speech(request: TTSRequest):

    api_key = os.getenv("SARVAM_API_KEY")

    if not api_key:

        raise HTTPException(
            status_code=500,
            detail="Sarvam API key is not configured."
        )

    # Language configuration
    if request.language == "te":

        language_code = "te-IN"
        speaker = "ratan"

    elif request.language == "hi":

        language_code = "hi-IN"
        speaker = "shubh"

    else:

        language_code = "en-IN"
        speaker = "shubh"

    try:

        client = SarvamAI(
            api_subscription_key=api_key
        )

        # Original assistant response
        speech_text = request.text

        # Convert Roman Telugu/Hindi into native script
        if request.language in ("te", "hi"):

            speech_text = convert_to_native_script(
                client,
                request.text,
                request.language
            )

        # Debug information
        print("\n========== TTS DEBUG ==========")

        print(
            "Selected language:",
            request.language
        )

        print(
            "Original text:",
            request.text
        )

        print(
            "Converted speech text:",
            speech_text
        )

        # Generate speech
        response = client.text_to_speech.convert(
            text=speech_text,
            model="bulbul:v3",
            language_code=language_code,
            speaker=speaker,
            pace=request.pace,
            speech_sample_rate=24000
        )

        if not response.audios:

            raise HTTPException(
                status_code=502,
                detail="Sarvam returned no audio."
            )

        # Decode generated audio
        audio_bytes = base64.b64decode(
            response.audios[0],
            validate=True
        )

        print("Audio generated successfully.")
        print("Audio size:", len(audio_bytes), "bytes")
        print("================================\n")

        return StreamingResponse(
            BytesIO(audio_bytes),
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'inline; filename="siva_speech.wav"'
            }
        )

    except HTTPException:
        raise

    except Exception as error:

        print(
            "Sarvam TTS Error:",
            repr(error)
        )

        raise HTTPException(
            status_code=502,
            detail="Speech generation failed. Check backend logs."
        )


# ==========================================
# SPEECH TO TEXT ENDPOINT
# ==========================================

@app.post("/stt")
async def speech_to_text(
    audio: UploadFile = File(...),
    language: Literal["en", "te", "hi"] = Form("en"),
):

    api_key = os.getenv("SARVAM_API_KEY")

    if not api_key:

        raise HTTPException(
            status_code=500,
            detail="Sarvam API key is not configured."
        )

    # Language mapping
    language_codes = {
        "en": "en-IN",
        "te": "te-IN",
        "hi": "hi-IN",
    }

    filename = audio.filename or "recording.webm"

    # Read uploaded audio
    audio_bytes = await audio.read()

    # Debug information
    print("\n========== STT DEBUG ==========")

    print("Filename:", filename)
    print("Content type:", audio.content_type)
    print("Audio size:", len(audio_bytes), "bytes")
    print("Selected language:", language)

    # Validate audio
    if not audio_bytes:

        raise HTTPException(
            status_code=400,
            detail="Uploaded audio is empty."
        )

    if len(audio_bytes) > 10 * 1024 * 1024:

        raise HTTPException(
            status_code=413,
            detail="Audio file must be smaller than 10 MB."
        )

    try:

        client = SarvamAI(
            api_subscription_key=api_key
        )

        # English: normal transcription
        # Telugu/Hindi: Roman-script transliteration
        mode = (
            "translit"
            if language in ("te", "hi")
            else "transcribe"
        )

        # Send audio to Sarvam AI
        response = client.speech_to_text.transcribe(
            file=(
                filename,
                BytesIO(audio_bytes)
            ),
            model="saaras:v4",
            mode=mode,
            language_code=language_codes[language],
        )

        transcript = (
            response.transcript or ""
        ).strip()

        # Debug response
        print(
            "Sarvam response:",
            repr(transcript)
        )

        print(
            "Detected language:",
            response.language_code
        )

        print(
            "Language probability:",
            response.language_probability
        )

        print("================================\n")

        if not transcript:

            raise HTTPException(
                status_code=422,
                detail=(
                    "Sarvam received the audio but detected no speech. "
                    "Please record again."
                )
            )

        return {
            "transcript": transcript,

            "language": (
                response.language_code
                or language_codes[language]
            ),

            "language_probability": (
                response.language_probability
            ),
        }

    except HTTPException:
        raise

    except Exception as error:

        print(
            "Sarvam STT Error:",
            repr(error)
        )

        raise HTTPException(
            status_code=502,
            detail="Speech recognition failed. Check backend logs."
        )

    finally:

        await audio.close()
