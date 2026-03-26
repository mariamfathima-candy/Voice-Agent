\# 🎯 Recruitment Voice Agent



A state-based conversational AI system that conducts automated recruitment calls, collects candidate responses, and evaluates candidates intelligently.



\---



\## 🚀 Overview



This agent simulates a real recruiter by engaging candidates in a structured voice conversation. It dynamically adapts based on candidate responses (e.g., fresher vs experienced) and captures relevant hiring data.



\---



\## ✨ Features



\* 📞 Automated recruitment call flow

\* 🧠 State-machine driven conversation

\* 🎙️ Real-time Speech-to-Text (Deepgram)

\* 🔊 Text-to-Speech responses

\* 🎯 Adaptive questioning logic

\* 💼 Employment-aware flow (skips irrelevant questions)

\* 📊 Candidate scoring system

\* 🔁 Rescheduling support



\---



\## 🧠 Intelligent Behavior



\* Skips company/role questions for students or unemployed candidates

\* Adjusts questions based on experience level

\* Handles “no experience” cases with justification-based questions

\* Avoids repetitive or irrelevant prompts

\* Extracts structured data from natural conversation



\---



\## 🏗️ Architecture



```

Controller → State Machine → Intent Detection → Dialog → DB → Scoring

```



\---



\## 📁 Project Structure



```

agents/recruitment\_agent/

├── calls/                     # Main controller loop

├── recruitment\_agent\_core/   # Dialog, intent, transitions

├── audio/                     # STT \& TTS modules

├── db/                        # Database models \& repository

├── scoring/                   # Candidate scoring engine

├── utils/                     # Logging \& helpers

```



\---



\## ▶️ How to Run



From project root:



```bash

python -m agents.recruitment\_agent.calls.controller

```



\---



\## ⚙️ Setup



\### 1. Install dependencies



```bash

pip install -r requirements.txt

```



\---



\### 2. Create `.env`



```

DEEPGRAM\_API\_KEY=your\_key

GROQ\_API\_KEY=your\_key

```



\---



\## 📊 Data Captured



\* Employment status

\* Current company \& role

\* Total \& relevant experience

\* Tech stack \& proficiency rating

\* Notice period

\* Expected salary (CTC)

\* Candidate score



\---



\## 💡 Highlights



\* Handles \*\*freshers vs experienced candidates intelligently\*\*

\* Fully modular and extensible

\* Clean separation of logic layers

\* Designed for integration into a \*\*multi-agent system\*\*



\---



\## 🔮 Future Enhancements



\* Multi-agent orchestration (support + recovery + recruitment)

\* Real call integration (Twilio / LiveKit)

\* Dashboard for analytics and reporting

\* Dynamic interview-style questioning



\---



\## 👩‍💻 Author



\*\*Mariam Fathima\*\*



