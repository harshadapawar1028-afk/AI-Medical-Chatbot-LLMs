# 🩺 AI Medical Chatbot Setup Guide

An AI-powered Medical Chatbot that helps users identify possible health conditions based on their symptoms. The application supports text input, voice input, symptom image upload, and medical report generation using Large Language Models (LLMs).

---

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation Steps](#installation-steps)
3. [Environment Configuration](#environment-configuration)
4. [Running the Application](#running-the-application)
5. [Project Directory Structure](#project-directory-structure)

---

## 🛠 Prerequisites
Before setting up the project, make sure you have the following installed on your system:
* **Python 3.9 to 3.11** (recommended version is 3.11)
* **FFmpeg** (required by `pydub` for audio processing)
  * *Windows:* Install via `winget install Gyan.FFmpeg` or download from [ffmpeg.org](https://ffmpeg.org).
  * *macOS:* Install via `brew install ffmpeg`.
  * *Linux:* Install via `sudo apt install ffmpeg`.

---

## 📥 Installation Steps

Follow these steps to set up the project locally:

### 1. Create a Virtual Environment
It is highly recommended to run the project in a isolated Python virtual environment:
```bash
# Navigate to the project directory
cd "AI Medical Chatbot"

# Create a virtual environment named "venv"
python -m venv venv

# Activate the virtual environment:
# On Windows (Command Prompt):
venv\Scripts\activate
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On macOS / Linux:
source venv/bin/activate
```

### 2. Install Required Dependencies
Run the following commands to install the essential packages:
```bash
# Upgrade pip to the latest version
python -m pip install --upgrade pip

# Install the primary dependencies
pip install gradio groq gTTS pydub deep-translator reportlab python-dotenv requests playwright
```

### 3. Install Playwright Browsers
The report generation module (`pdf_generator.py`) uses Playwright to compile and render HTML reports to PDF. Install the headless browser binary:
```bash
playwright install chromium
```

---

## 🔑 Environment Configuration

1. Create a file named `.env` in the root directory of the project.
2. Add your **Groq API Key** inside the `.env` file:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

*(Note: Get your Groq API key from the [Groq Console](https://console.groq.com/keys).)*

---

## 🚀 Running the Application

Once the installation is complete and the `.env` file is configured, launch the server:
```bash
python gradio_app.py
```

After launching, you will see output similar to this in the console:
```text
* Running on local URL:  http://127.0.0.1:7860
* Running on public URL: https://xxxxxxxxxxxxxx.gradio.live
```
Open either of the links in your browser to start using the medical chatbot!

---

## 📂 Project Directory Structure

```text
├── gradio_app.py           # Main application UI and orchestration logic
├── brain_of_the_doctor.py  # Medical image/symptom analysis via Llama 4 Scout Vision
├── voice_of_the_paitent.py # Audio transcription (STT) via Groq Whisper
├── voice_of_the_doctor.py  # Speech generation (TTS) via gTTS
├── translator.py           # Localization/translation logic (EN, HI, MR)
├── pdf_generator.py        # PDF medical report generation via Playwright
├── chat_memory.py          # Session memory helper functions
├── chat_history.json       # Persisted conversations
├── voice_reports/          # Folder containing generated audio responses
├── pimple_on_face_treatment_5de066a841.webp # Localized test image
└── .env                    # Environment variables (API Keys)
```

---

## ☁️ OneDrive Compatibility & Sync Warning

### 🔍 What we fixed:
Previously, the standalone developer test in `brain_of_the_doctor.py` had a hardcoded file path pointing to a user-specific OneDrive directory: `C:\Users\LENOVO\OneDrive\pimple_on_face_treatment_5de066a841.webp`.
We have resolved this by:
1. Copying the test image directly into the workspace repository (`pimple_on_face_treatment_5de066a841.webp`).
2. Updating the codebase to dynamically resolve the image path relative to the script directory using `os.path`.

This ensures the **AI Medical Chatbot is fully self-contained** and does not crash or depend on external OneDrive directories.

### ⚠️ IMPORTANT Reminder for OneDrive Users:
If you run Python applications or compile virtual environments (`venv`) inside a OneDrive-synced folder (such as `Desktop` or `Documents` on Windows), OneDrive may continuously sync the generated files (like package binaries in `venv` or audio outputs in `voice_reports/`). 

This syncing process **does not affect the chatbot's internal logic**, but it can sometimes cause:
* **File lock warnings** or permission errors (if OneDrive tries to sync a file while Python is writing to it).
* **Performance drops** due to OneDrive background sync activity.

**Recommendations:**
1. **Keep it local:** If you encounter sync errors or lags, move the project folder out of OneDrive to a local path (e.g. `C:\AI Medical Chatbot\`).
2. **Exclude venv:** If you must keep it in OneDrive, consider pausing OneDrive sync while developing or configure OneDrive to "Always keep on this device" for this folder to prevent online-only files from causing latency.
```
