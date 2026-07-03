import os
from groq import Groq


def transcribe_with_groq(
    GROQ_API_KEY,
    audio_filepath,
    stt_model="whisper-large-v3",
    language="en"
):
    try:
        if not audio_filepath or not os.path.exists(audio_filepath):
            return f"STT Failed: Audio file not found at '{audio_filepath}'"

        client = Groq(api_key=GROQ_API_KEY)

        with open(audio_filepath, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                file=(os.path.basename(audio_filepath), audio_file.read()),
                model=stt_model,
                language=language
            )

        return transcription.text

    except Exception as e:
        print("STT EXCEPTION:", str(e))
        return f"Speech recognition error: {str(e)}"