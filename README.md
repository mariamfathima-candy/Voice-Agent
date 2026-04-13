# 🎙️ Multilingual Loan Recovery Agent

## 📌 Overview
This project implements a **voice-based conversational AI system** for loan recovery.

The agent interacts with users regarding missed EMI payments, understands their situation, and negotiates repayment in a structured and empathetic manner.

---

## 🧠 Key Features

- 🎤 Real-time voice interaction (Speech-to-Text + Text-to-Speech)
- 🌍 Multilingual support (12+ languages)
- 🤖 LLM-powered responses using Groq
- ⚙️ Policy-driven conversation flow
- 🔁 Robust fallback mechanisms
- 💬 Intent detection (forgot vs hardship)
- 🤝 Negotiation and repayment commitment tracking

---

## 🏗️ Architecture

Speech → STT → Translate → LLM + PolicyEngine → Translate → TTS

### Tech Stack:
- **STT**: Deepgram  
- **TTS**: Deepgram (English), ElevenLabs (Non-English)  
- **LLM**: Groq  
- **Translation**: deep-translator  

---

## 🔄 Conversation Flow
reason → forgot → date
reason → hardship → options → negotiation → date → confirm → end


---

## 🌐 Supported Languages

English (default), Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali,  
Spanish, French, German, Japanese, Korean  

---

## ⚠️ Design Decisions

- Conversation language remains fixed after selection  
- English is used internally for processing  
- Fallback mechanisms ensure robustness for STT and TTS failures  

---

## ▶️ Run Instructions

```bash
pip install -r requirements.txt
python main.py

## Version
Loan Recovery Agent v1.0