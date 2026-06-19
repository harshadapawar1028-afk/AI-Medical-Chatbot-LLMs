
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

The patient will provide:
1. Symptoms (from speech)
2. A medical image (optional)

Analyze both carefully and respond in medical format only.
"""


def process_inputs(patient_name, patient_age, language, audio_filepath, image_filepath):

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

        # ---------------- IMAGE ANALYSIS ----------------
        try:
            if image_filepath:
                doctor_response = analyze_image_with_query(
                    query=system_prompt + "\nSymptoms:\n" + speech_to_text_output,
                    model="meta-llama/llama-4-scout-17b-16e-instruct",
                    image_path=image_filepath
                )
            else:
                doctor_response = "No image uploaded. Please upload for better diagnosis."

        except Exception as e:
            print("IMAGE ERROR:", e)
            doctor_response = "Image analysis failed"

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
            audio_output = text_to_speech(doctor_response)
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
with gr.Blocks(title="AI Medical Chatbot") as demo:

    gr.Markdown("# 🩺 AI Medical Chatbot")

    with gr.Row():
        patient_name = gr.Textbox(label="Patient Name")
        patient_age = gr.Number(label="Age")

        language = gr.Dropdown(
            ["English", "Hindi", "Marathi"],
            value="English",
            label="Language"
        )

    audio_input = gr.Audio(sources=["microphone"], type="filepath", label="Record Symptoms")
    image_input = gr.Image(type="filepath", label="Medical Image")

    analyze_btn = gr.Button("Analyze")
    clear_btn = gr.Button("🗑 Clear Chat")

    speech_output = gr.Textbox(label="Speech to Text", lines=5)
    doctor_output = gr.Textbox(label="Doctor Response", lines=15)
    audio_output = gr.Audio(label="Doctor Voice Response")
    history_output = gr.Textbox(label="Chat History", lines=10)
    pdf_output = gr.File(label="Download Medical Report")

    analyze_btn.click(
        fn=process_inputs,
        inputs=[patient_name, patient_age, language, audio_input, image_input],
        outputs=[speech_output, doctor_output, audio_output, history_output, pdf_output]
    )

    clear_btn.click(
        fn=clear_chat,
        outputs=[speech_output, doctor_output, audio_output, history_output, pdf_output]
    )

demo.launch(share=True)