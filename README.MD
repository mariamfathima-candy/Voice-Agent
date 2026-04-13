# 🧠 StorHub Voice Review Agent — README

## 📋 Overview

This repository contains a **real-time AI voice agent** built for **StorHub Self Storage** that:

* Communicates naturally with customers via **voice or text**.
* Collects **feedback and Google reviews** after services.
* Uses **LangGraph’s state-of-the-art memory system** for contextual recall.
* Runs on **LiveKit** for real-time speech input/output.
* Uses a **RAG (Retrieval-Augmented Generation)** layer to ground responses in StorHub knowledge.
* Achieves **sub-1 second latency** through async streaming and in-memory vector search.

---

## 🏗️ System Architecture

### 🔸 Core Flow

```
Customer (Voice/Text)
     ↓
LiveKit → Google Realtime STT (transcribes speech)
     ↓
LangGraph StateGraph Engine
     ↓
 ┌──────────────────────────────────────────┐
 │ Greeting → Feedback → Review → Follow-up │
 └──────────────────────────────────────────┘
     ↓
MemoryManager (Summary + Vector + KV)
     ↓
Google Realtime LLM → streaming response
     ↓
LiveKit → voice synthesis output
```

### 🔹 Memory Layers

| Memory Type      | Purpose                                 | Implementation        |
| ---------------- | --------------------------------------- | --------------------- |
| `SummaryMemory`  | short-term summary of last 3–5 turns    | LangGraph built-in    |
| `VectorMemory`   | long-term semantic recall (RAG)         | LangGraph + FAISS     |
| `KeyValueMemory` | store per-user sentiment, review status | LangGraph state store |

All managed by a single `MemoryManager` in `memory_manager.py`.

---

## ⚙️ Technologies & Tools

| Tool                        | Purpose                                               |
| --------------------------- | ----------------------------------------------------- |
| 🧩 **LangGraph**            | Core state engine (replaces LangChain memory)         |
| 🔊 **LiveKit**              | Real-time voice streaming platform                    |
| 🗣️ **Google Realtime API** | Speech-to-text + TTS + Realtime LLM                   |
| 🧠 **FAISS**                | Vector store for semantic retrieval (RAG)             |
| 🤖 **SentenceTransformers** | Generates embeddings for RAG                          |
| 🪶 **AsyncIO**              | Handles concurrent memory + inference for low latency |
| 🧾 **Python-Dotenv**        | Loads API credentials from `.env`                     |
| 💾 **Mem0AI (optional)**    | Local persistence for backup logging                  |
| 🧱 **Pandas / CSV**         | Simple call logging and review tracking               |

---

## 🧰 Repository Structure

```
📦 storhub-voice-agent/
├── agent.py                # Voice agent core logic (LangGraph + LiveKit)
├── agent_graph.py          # LangGraph node flow definition (Greeting → Review)
├── memory_manager.py       # LangGraph memory layers (Summary, Vector, KV)
├── prompts.py              # Agent prompt templates (brand voice)
├── tools.py                # Helper utilities for CRM / CSV updates
├── call_harness.py         # Entrypoint for LiveKit worker
├── ingest_knowledge.py     # Seeds RAG index with StorHub brand data
├── calls.csv               # Example call log (demo data)
├── requirements.txt        # Dependencies
├── .env                    # Environment variables
└── README.md               # Documentation (this file)
```

---

## 🚀 Setup Guide

### 1️⃣ Prerequisites

* Python **3.10+**
* LiveKit Cloud project with **API key and secret**
* Google Realtime access (for LLM/STT/TTS)
* macOS, Linux, or Windows environment

---

### 2️⃣ Clone and create environment

```bash
git clone https://github.com/yourusername/storhub-voice-agent.git
cd storhub-voice-agent
python -m venv .venv
source .venv/bin/activate   # (Windows: .venv\Scripts\activate)
```

---

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4️⃣ Configure environment variables

Create a `.env` file in the root:

```bash
LIVEKIT_URL=wss://voice-agent-yourinstance.livekit.cloud
LIVEKIT_API_KEY=YOUR_LIVEKIT_KEY
LIVEKIT_API_SECRET=YOUR_LIVEKIT_SECRET
GOOGLE_API_KEY=YOUR_GOOGLE_KEY
MEM0_API_KEY=local
```

> **Note:** Keep your `.env` file private (add it to `.gitignore`).

---

### 5️⃣ Seed your RAG knowledge base

```bash
python ingest_knowledge.py
```

This builds the FAISS index with core StorHub knowledge (you can expand this file).

---

### 6️⃣ Launch the LiveKit voice agent

```bash
python call_harness.py
```

Expected startup output:

```
🚀 Launching StorHub Voice Agent (LangGraph+RAG)
🌐 LiveKit URL: wss://voice-agent-xxxx.livekit.cloud
✅ LangGraph memories initialized
✅ Waiting for greeting...
```

---

### 7️⃣ Test in console mode

When you see:

```
Press [Ctrl+B] to toggle between Text/Audio mode, [Q] to quit.
```

Type:

```
You: Hello
Agent: Hello! This is Sana from StorHub. Could you share how your experience was?
```

Then:

```
You: It was great!
Agent: That’s wonderful to hear! Could you please leave us a quick Google review?
```

---

## 🧩 File Details

### 🧠 `memory_manager.py`

Implements LangGraph-native memories:

* **SummaryMemory:** stores compact recent dialogue context
* **VectorMemory:** FAISS index for semantic RAG lookup
* **KeyValueMemory:** quick per-user fields (e.g., sentiment, review given)

All handled asynchronously for minimal blocking.

---

### 🧩 `agent_graph.py`

Defines the LangGraph `StateGraph`:

* Nodes: `Greeting → Feedback → Review → FollowUp`
* Each node runs small async tasks for memory update and LLM generation.
* Flow automatically branches on sentiment (positive / neutral / negative).

Example:

```python
graph = StateGraph()

graph.add_node("Greeting", GreetingNode())
graph.add_node("Feedback", FeedbackNode())
graph.add_node("Review", ReviewNode())
graph.add_node("FollowUp", FollowUpNode())

graph.add_edge("Greeting", "Feedback")
graph.add_edge("Feedback", "Review")
graph.add_edge("Review", "FollowUp")
graph.add_edge("FollowUp", END)
```

---

### 🧩 `agent.py`

Main runtime file:

* Initializes LiveKit connection.
* Embeds the LangGraph graph inside an `Assistant` class.
* Starts voice streaming and memory handling.
* Supports token streaming → voice playback in parallel.

---

### 🧩 `prompts.py`

Contains brand-consistent system prompts:

* `AGENT_INSTRUCTION` → defines overall tone (“warm, empathetic, concise”)
* `SESSION_INSTRUCTION` → describes session goal (follow-up, review request)
* `STORHUB_PROMPT` → final RAG-enhanced prompt per turn

---

### 🧩 `tools.py`

Utility functions to read and update customer data:

* Reads from `calls.csv`
* Gathers `service_taken`, `location`, `status`
* Updates `review_status` or schedules callbacks

---

### 🧩 `call_harness.py`

Starts the agent in LiveKit environment:

* Loads `.env` credentials
* Creates a `WorkerOptions` object
* Runs the LangGraph-powered `entrypoint()`

---

### 🧩 `ingest_knowledge.py`

One-time script to index knowledge documents (e.g. website text) into FAISS vector memory.

---

## 🕒 Latency Design

| Stage                       | Target           | Strategy                                |
| --------------------------- | ---------------- | --------------------------------------- |
| STT (speech recognition)    | 200–300 ms       | Google Realtime streaming               |
| RAG + summary memory        | 20–40 ms         | async local FAISS + incremental summary |
| LLM token generation        | 300–450 ms       | streaming inference                     |
| Voice playback              | 100–200 ms       | token-level synthesis                   |
| **Total perceived latency** | **≈ 600–800 ms** | ✅ human-level                           |

Optimizations:

* `asyncio.gather()` runs retrieval + summary concurrently.
* Token streaming allows speaking before generation completes.
* FAISS index cached in RAM, not queried remotely.
* Summarization only updates every few turns (not per token).

---

## 🧠 Memory Flow Example

| Step                       | Memory Type      | Example                          |
| -------------------------- | ---------------- | -------------------------------- |
| Customer says “Hello”      | —                | triggers `GreetingNode`          |
| “It was great!”            | `SummaryMemory`  | stores: *User said it was great* |
| —                          | `VectorMemory`   | adds new example to FAISS index  |
| —                          | `KeyValueMemory` | sets sentiment = positive        |
| Agent invites review       | —                | continues to `ReviewNode`        |
| Customer says “I left one” | `KeyValueMemory` | sets review_status = done        |
| Agent thanks them          | —                | session ends gracefully          |

---

## 🔐 Data Logging

`calls.csv` stores:
| timestamp | user_id | user_text | agent_text | sentiment |

Optional: you can link this to your CRM for analytics.

---

## 🔄 Scalability

* Each LiveKit worker = 1 agent instance.
* Stateless between calls (memory stored in FAISS + summary files).
* Deploy multiple workers behind LiveKit Cloud for parallel calls.

---

## 🧪 Testing Checklist

| Scenario                 | Expected Behavior                             |
| ------------------------ | --------------------------------------------- |
| Customer says “hello”    | Agent greets & introduces itself              |
| Feedback positive        | Agent invites Google review                   |
| Feedback neutral         | Agent probes gently                           |
| Feedback negative        | Agent apologizes sincerely                    |
| Says “I’ll review later” | Agent offers callback                         |
| Restarts session         | Memory recall reuses summary + vector context |

---

## 🧰 Developer Notes

| Area                   | Tip                                                        |
| ---------------------- | ---------------------------------------------------------- |
| **Memory Tuning**      | Adjust `max_turns` in `SummaryMemory` (default 6)          |
| **FAISS Index Size**   | For >10k entries, switch to `IndexHNSWFlat`                |
| **Streaming Playback** | Check `participant.publish_audio()` supports partial text  |
| **Logging**            | Add `LOG_LEVEL=DEBUG` in `.env` for verbose output         |
| **Extensibility**      | Add nodes to LangGraph (e.g., `ApologyNode`, `UpsellNode`) |

---

## 🧩 Example Live Flow (Transcript)

```
You: Hello
Agent: Hello! This is Sana from StorHub. You recently used our storage service — could you share your experience?
You: It was great, thank you.
Agent: That’s wonderful to hear! Could you please leave us a quick Google review? I can wait or call you back later.
You: Sure, I’ll do it.
Agent: Perfect! Thank you so much for helping us grow, we really appreciate it.
```

---

## 🧠 Extending the Agent

You can extend this repo to:

* Handle **multi-turn sales flows** (LangGraph branches)
* Integrate with **CRM APIs** for dynamic data fetch
* Add **OpenAI Whisper or Deepgram** for alternative STT
* Use **OpenAI Realtime API** for streaming LLMs instead of Google

---

## 🧩 License

MIT License © 2025 StorHub Voice AI Demo

---

## 🧩 Maintainers

* **Lead Developer:** Sandhya G.
* **Voice AI Architecture:** GPT-5 Co-Design
* **LangGraph Integration:** LangGraph Labs
* **RAG Optimization:** LiveKit AI Core