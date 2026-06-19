from gtts import gTTS

tts = gTTS(
    text="नमस्कार, मी तुमचा एआय डॉक्टर आहे. तुम्हाला कशी मदत करू शकतो?",
    lang="mr"
)

tts.save("marathi_test.mp3")

print("Marathi voice created successfully!")