from deep_translator import GoogleTranslator


def translate_text(text, language):

    if not text:
        return text

    language_map = {
        "English": "en",
        "Hindi": "hi",
        "Marathi": "mr"
    }

    target_lang = language_map.get(language, "en")

    translated_text = GoogleTranslator(
        source="auto",
        target=target_lang
    ).translate(text)

    return translated_text