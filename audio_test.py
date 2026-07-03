import gradio as gr

def show_audio(audio):
    print("Received:", audio)
    return str(audio)

with gr.Blocks() as demo:
    audio = gr.Audio(
        sources="microphone",
        type="filepath",
        format="wav",
        label="Record Audio"
    )

    btn = gr.Button("Submit")
    output = gr.Textbox()

    btn.click(show_audio, inputs=audio, outputs=output)

demo.launch(debug=True)