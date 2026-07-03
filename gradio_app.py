import sys
import io

# Force UTF-8 encoding for stdout and stderr on Windows to support Unicode characters
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

from dotenv import load_dotenv
load_dotenv()

import os
import gradio as gr

from brain_of_the_doctor import analyze_image_with_query
from voice_of_the_paitent import transcribe_with_groq
from voice_of_the_doctor import text_to_speech
from chat_memory import save_chat, get_history, clear_history
from pdf_generator import generate_pdf
from translator import translate_text


system_prompt = """
You are an experienced AI Medical Assistant.

The patient may provide:
1. Symptoms (speech)
2. A medical image (optional)

Analyze the information carefully.

Respond ONLY in the following format:

 Patient Symptoms
- Summarize the symptoms.

 Possible Condition
- List possible conditions.
- Mention confidence (Low/Medium/High).

 Severity
- Mild / Moderate / Severe

 Possible Causes
- Explain possible causes.

 Recommended Tests
- Suggest medical tests if needed.

 General Medicines Information
For each commonly used medicine, provide:

Medicine Name:
Purpose:
How it works:
Common adult dosage (general information only):
Common side effects:
Who should avoid it:
Important precautions:

Mention 2-4 commonly used medicines if appropriate.

## Home Care
- Lifestyle and home remedies.

## When to Visit a Doctor
- Mention warning signs.

## Disclaimer
This information is for educational purposes only and is not a medical prescription. Consult a qualified healthcare professional before taking any medication.
"""


def process_inputs(patient_name, patient_age, language, audio_filepath, image_filepath):
    print("=" * 50)
    print("Audio filepath:", audio_filepath)
    print("Type:", type(audio_filepath))
    print("=" * 50)

    try:

        lang_code = {
            "English": "en",
            "Hindi": "hi",
            "Marathi": "mr"
        }

        selected_lang = lang_code.get(language, "en")

        # ---------------- SPEECH TO TEXT ----------------
        try:
            if not audio_filepath:
                speech_to_text_output = "No audio detected."
            else:
                speech_to_text_output = transcribe_with_groq(
                    GROQ_API_KEY=os.environ.get("GROQ_API_KEY"),
                    audio_filepath=audio_filepath,
                    stt_model="whisper-large-v3",
                    language=selected_lang
                )

            # SAFE CHECK
            if not speech_to_text_output:
                speech_to_text_output = "No speech detected or transcription failed."

        except Exception as e:
            print("STT ERROR:", e)
            speech_to_text_output = "Speech recognition failed"

        # ---------------- DIAGNOSIS ANALYSIS ----------------
        try:
            # The model is invoked whether or not an image is uploaded (image is optional)
            doctor_response = analyze_image_with_query(
                query=system_prompt + "\nSymptoms:\n" + speech_to_text_output,
                model="meta-llama/llama-4-scout-17b-16e-instruct",
                image_path=image_filepath if image_filepath else None
            )

        except Exception as e:
            print("DIAGNOSIS ERROR:", e)
            doctor_response = "Medical analysis failed"

        # ---------------- TRANSLATION ----------------
        try:
            doctor_response = translate_text(doctor_response, language)
        except Exception as e:
            print("TRANSLATION ERROR:", e)

        # ---------------- CHAT MEMORY ----------------
        try:
            save_chat(speech_to_text_output, doctor_response)
            history = get_history()
        except Exception as e:
            print("CHAT ERROR:", e)
            history = []

        history_text = ""
        for i, chat in enumerate(history, start=1):
            history_text += (
                f"Conversation {i}\n"
                f"Patient : {chat.get('Patient','')}\n"
                f"Doctor  : {chat.get('Doctor','')}\n\n"
            )

        # ---------------- TEXT TO SPEECH ----------------
        try:
            audio_output = text_to_speech(doctor_response, language=selected_lang)
        except Exception as e:
            print("TTS ERROR:", e)
            audio_output = None

        # ---------------- PDF GENERATION ----------------
        try:
            pdf_path = generate_pdf(
                patient_name=patient_name,
                patient_age=patient_age,
                symptoms=speech_to_text_output,
                doctor_response=doctor_response
            )
        except Exception as e:
            print("PDF ERROR:", e)
            pdf_path = None

        return (
            speech_to_text_output,
            doctor_response,
            audio_output,
            history_text,
            pdf_path
        )

    except Exception as e:
        print("MAIN ERROR:", e)

        return (
            "Error occurred",
            str(e),
            None,
            "",
            None
        )


# ---------------- CLEAR CHAT ----------------
def clear_chat():
    clear_history()
    return ("", "", None, "", None)


# ---------------- UI ----------------

css = open("style.css", encoding="utf-8").read()

with gr.Blocks(css=css, title="AI Medical Chatbot") as demo:

    with gr.Tabs():

        # ==========================
        # HOME TAB
        # ==========================
        with gr.Tab("🏠 Home"):

            gr.Markdown("""
            # 🩺 AI Medical Chatbot

            ### ✨ Your Personal Health Assistant
            """)

            with gr.Row():
                patient_name = gr.Textbox(label="Patient Name")
                patient_age = gr.Number(label="Age")

                language = gr.Dropdown(
                    ["English", "Hindi", "Marathi"],
                    value="English",
                    label="Language"
                )

            audio_input = gr.Audio(
                sources=["microphone", "upload"],
                type="filepath",
                label="Record or Upload Symptoms"
            )

            image_input = gr.Image(
                type="filepath",
                label="Medical Image"
            )

            with gr.Row():
                analyze_btn = gr.Button("🔍 Analyze")
                clear_btn = gr.Button("🗑 Clear Chat")

            speech_output = gr.Textbox(
                label="Speech to Text",
                lines=5
            )

            doctor_output = gr.Textbox(
                label="Doctor Response",
                lines=15
            )

            audio_output = gr.Audio(
                label="Doctor Voice Response"
            )

            pdf_output = gr.File(
                label="Download Medical Report"
            )

        # ==========================
        # CHAT HISTORY TAB
        # ==========================
        with gr.Tab("📜 Chat History"):

            history_output = gr.Textbox(
                label="Conversation History",
                lines=20,
                interactive=False
            )

            with gr.Row():
                refresh_btn = gr.Button("🔄 Refresh")
                clear_history_btn = gr.Button("🗑 Clear History")

    # ==========================
    # FUNCTIONS
    # ==========================

    def show_history():

        history = get_history()

        if not history:
            return "No previous conversations."

        text = ""

        for i, chat in enumerate(history, start=1):

            text += (
                f"Conversation {i}\n"
                f"Patient : {chat.get('Patient','')}\n"
                f"Doctor  : {chat.get('Doctor','')}\n"
                f"{'-'*40}\n\n"
            )

        return text

    def clear_only_history():

        clear_history()

        return "History cleared successfully."

    # ==========================
    # BUTTON EVENTS
    # ==========================

    analyze_btn.click(
        fn=process_inputs,
        inputs=[
            patient_name,
            patient_age,
            language,
            audio_input,
            image_input
        ],
        outputs=[
            speech_output,
            doctor_output,
            audio_output,
            history_output,
            pdf_output
        ]
    )

    clear_btn.click(
        fn=clear_chat,
        outputs=[
            speech_output,
            doctor_output,
            audio_output,
            history_output,
            pdf_output
        ]
    )

    refresh_btn.click(
        fn=show_history,
        outputs=history_output
    )

    clear_history_btn.click(
        fn=clear_only_history,
        outputs=history_output
    )

# ==========================
# Launch
# ==========================

if __name__ == "__main__":

    try:
        demo.launch(share=True)

    except Exception as e:
        print(e)
        demo.launch(share=False)