import gradio as gr

def test(audio):
    print("TYPE:", type(audio))
    print("VALUE:", audio)
    return str(audio)

with gr.Blocks() as demo:
    mic = gr.Audio(
        sources=["microphone"],
        type="filepath"
    )

    output = gr.Textbox()

    mic.change(
        test,
        inputs=mic,
        outputs=output
    )

demo.launch()