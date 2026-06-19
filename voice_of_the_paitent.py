import os
import requests


def transcribe_with_groq(
    GROQ_API_KEY,
    audio_filepath,
    stt_model="whisper-large-v3",
    language="en"
):

    try:
        url = "https://api.groq.com/openai/v1/audio/transcriptions"

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}"
        }

        with open(audio_filepath, "rb") as audio_file:
            files = {
                "file": audio_file
            }

            data = {
                "model": stt_model,
                "language": language
            }

            response = requests.post(
                url,
                headers=headers,
                files=files,
                data=data
            )

        print("GROQ STATUS:", response.status_code)
        try:
            # Safely print on Windows terminal by encoding as utf-8
            print("GROQ RESPONSE:", response.text.encode('utf-8', errors='replace').decode('utf-8'))
        except Exception:
            pass

        if response.status_code != 200:
            return f"STT Failed: {response.text}"

        return response.json().get("text", "No text returned")

    except Exception as e:
        print("STT EXCEPTION:", str(e))
        return f"Speech recognition error: {str(e)}"