import json
import os

CHAT_FILE = "chat_history.json"


def load_history():
    """Load chat history from JSON file."""
    if os.path.exists(CHAT_FILE):
        try:
            with open(CHAT_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except json.JSONDecodeError:
            return []
    return []


def save_history(history):
    """Save chat history to JSON file."""
    with open(CHAT_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)


def save_chat(user_message, doctor_response):

    history = load_history()

    history.append({
        "Patient": user_message,
        "Doctor": doctor_response
    })

    save_history(history)
    


def get_history():
    """Return all chat history."""
    return load_history()


def clear_history():
    """Delete all chat history."""
    save_history([])

    # Optional: Delete the file instead of emptying it
    # if os.path.exists(CHAT_FILE):
    #     os.remove(CHAT_FILE)

    return "Chat history cleared successfully!"