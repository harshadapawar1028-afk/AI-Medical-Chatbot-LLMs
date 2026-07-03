import base64
import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def encode_image(image_path):
    """Encode image to Base64."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def get_image_mime_type(image_path):
    """Detect image MIME type from file extension."""
    ext = os.path.splitext(image_path)[1].lower()

    if ext == ".png":
        return "image/png"
    elif ext in [".jpg", ".jpeg"]:
        return "image/jpeg"
    elif ext == ".webp":
        return "image/webp"
    else:
        # Default
        return "image/jpeg"


def analyze_image_with_query(query, model, image_path=None):
    """
    Analyze medical symptoms (and optional image) with patient's query.
    """

    medical_prompt = f"""
You are an experienced AI Medical Assistant.

The patient has provided symptoms and details.

Patient Symptoms:
{query}

IMPORTANT RULES:
- Focus ONLY on medically relevant findings.
- Do NOT describe image colors.
- Do NOT describe background.
- Do NOT describe camera angle.
- Do NOT describe object position.
- Do NOT mention image quality.
- Ignore non-medical objects.

Respond ONLY in this format:

Possible Condition:
Reason:

Recommended OTC Medicines:
- Medicine 1
- Medicine 2

Home Care:
- ...

Diet Advice:
- ...

Consult a doctor immediately if:
- ...

Disclaimer:
This is AI-generated information and is not a substitute for professional medical advice.
"""

    content_list = [
        {
            "type": "text",
            "text": medical_prompt
        }
    ]

    if image_path:
        encoded_image = encode_image(image_path)
        mime_type = get_image_mime_type(image_path)
        content_list.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:{mime_type};base64,{encoded_image}"
            }
        })

    chat_completion = client.chat.completions.create(
        model=model,
        max_tokens=600,
        messages=[
            {
                "role": "user",
                "content": content_list
            }
        ]
    )

    return chat_completion.choices[0].message.content


# ---------------- TEST ---------------- #

if __name__ == "__main__":

    test_query = """
Patient Symptoms:
Pimples on face with redness and pain.
"""

    model = "meta-llama/llama-4-scout-17b-16e-instruct"

    # Use relative path to avoid dependency on absolute OneDrive folders
    current_dir = os.path.dirname(os.path.abspath(__file__))
    image_path = os.path.join(current_dir, "pimple_on_face_treatment_5de066a841.webp")

    result = analyze_image_with_query(
        query=test_query,
        model=model,
        image_path=image_path
    )

    print(result)