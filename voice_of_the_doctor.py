from gtts import gTTS
from datetime import datetime
import os


def text_to_speech(input_text, language="en"):

    os.makedirs("voice_reports", exist_ok=True)

    filename = (
        f"voice_reports/doctor_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
    )

    tts = gTTS(
        text=input_text,
        lang=language,
        slow=False
    )

    tts.save(filename)

    return filename