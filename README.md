# VoiceOS – AI-Powered Voice-Controlled PC Assistant

**VoiceOS** is a Python-based Windows desktop voice assistant designed to make computer interaction easier through natural voice commands. Its intelligent assistant, **Parth**, can understand spoken instructions, perform PC operations, monitor system resources, and answer general questions using a locally running AI model.

## 🚀 Features

- **Voice Recognition:** Understands user commands through speech recognition.
- **Application Control:** Opens supported Windows applications with a permission confirmation mechanism.
- **Browser Automation:** Opens websites and searches Google and YouTube for requested content.
- **System Monitoring:** Monitors CPU, RAM, disk usage, battery information, and resource-intensive processes.
- **AI-Powered Responses:** Uses Ollama with the Qwen 2.5 3B model to answer general questions locally.
- **Text-to-Speech:** Responds to users through spoken audio.
- **Interactive Dashboard:** Provides a desktop interface for controlling and monitoring the assistant.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| PySide6 | Desktop dashboard |
| SpeechRecognition | Speech input |
| pyttsx3 | Text-to-speech |
| Ollama | Local AI integration |
| Qwen 2.5 3B | Language model |
| psutil | System monitoring |
| SQLite | Local data storage support |

## 📂 Project Structure

```text
VoiceOS/
│
├── backend/
│   ├── ai/
│   ├── commands/
│   ├── monitoring/
│   ├── nlp/
│   ├── response/
│   ├── security/
│   └── speech/
│
├── frontend/
├── database/
├── assets/
├── models/
├── tests/
│
├── main.py
├── config.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/roysoumik-coder/VoiceOS.git
```

### 2. Enter the project directory

```bash
cd VoiceOS
```

### 3. Create a virtual environment

```bash
py -3.12 -m venv .venv
```

### 4. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Install and start Ollama

Install Ollama and download the model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running before starting VoiceOS.

### 7. Run the application

```bash
python main.py
```

## 🎙️ Example Voice Commands

- "Open Notepad."
- "Open YouTube."
- "Play Python tutorials on YouTube."
- "Search Google for Python courses."
- "What time is it?"
- "What is my RAM usage?"
- "Which application is using the most RAM?"
- "Show the top CPU-consuming processes."

## 🔐 Security and Permission Control

VoiceOS includes a confirmation mechanism for supported application launches. The assistant asks for user approval before launching applications that require permission.

## 🎯 Project Objective

The objective of VoiceOS is to develop an intelligent, voice-controlled desktop assistant that improves accessibility and convenience by combining speech recognition, natural language processing, local AI, and system automation.

## 🔮 Future Enhancements

- Persistent conversational memory.
- Improved offline speech recognition.
- More advanced natural language understanding.
- Additional Windows automation features.
- Enhanced dashboard and personalization.

## 👨‍💻 Developer

**Soumik Roy**

GitHub: [roysoumik-coder](https://github.com/roysoumik-coder)

**Project:** VoiceOS – AI-Powered Voice-Controlled PC Assistant  
**Assistant Name:** Parth

## 🖥️ Application Dashboard

Here is a preview of the VoiceOS dashboard featuring
the Parth AI assistant, live system monitoring,
and voice-control interface.

![VoiceOS Dashboard](screenshorts/dashboard.webp.webp)


---

*Developed as a B.Tech Third-year project.*
