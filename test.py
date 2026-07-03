from pdf_generator import generate_pdf

pdf = generate_pdf(
    "John Doe",
    "30",
    "Patient has fever and headache.",
    "Take paracetamol 500mg three times a day."
)

print("Generated:", pdf)