from pdf_generator import generate_pdf

pdf = generate_pdf(
    "Patient has fever and headache.",
    "रोगी को बुखार और सिरदर्द है।",
    "रुग्णाला ताप आणि डोकेदुखी आहे."
)

print("Generated:", pdf)