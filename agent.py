import os
import csv
import asyncio
from datetime import datetime
from dotenv import load_dotenv

from livekit import agents
from livekit.agents import Agent, AgentSession, RoomInputOptions

# Optional plugins
try:
    from livekit.plugins import noise_cancellation, google
except ImportError:
    from livekit.plugins import google
    noise_cancellation = None

from mem0 import MemoryClient
from prompts import AGENT_INSTRUCTION, SESSION_INSTRUCTION, STORHUB_PROMPT
from tools import (
    gather_company_info,
)

load_dotenv()

CSV_LOG_PATH = os.path.join(os.getcwd(), "calls.csv")


# 🧠 Simple Memory Manager
class MemoryManager:
    def __init__(self):
        self.client = MemoryClient(api_key=os.getenv("MEM0_API_KEY", "local"))

    def recall_context(self, user_id: str, topic: str):
        try:
            results = self.client.search(f"{user_id} {topic}")
            return results[0].content if results else ""
        except Exception:
            return ""

    def remember(self, user_id: str, text: str):
        try:
            self.client.add(f"{user_id}: {text}")
        except Exception:
            pass


# 🧩 Sentiment classifier
def detect_sentiment(text: str) -> str:
    t = text.lower()
    pos = ["good", "great", "excellent", "happy", "satisfied", "nice", "amazing", "love"]
    neg = ["bad", "problem", "issue", "disappointed", "terrible", "awful", "not happy"]
    if any(p in t for p in pos):
        return "positive"
    if any(n in t for n in neg):
        return "negative"
    return "neutral"


# 🧾 Helper to append call logs safely
def _append_csv_row(row: list):
    header_needed = not os.path.exists(CSV_LOG_PATH)
    try:
        with open(CSV_LOG_PATH, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if header_needed:
                writer.writerow(["timestamp", "user_id", "user_text", "agent_text", "sentiment"])
            writer.writerow(row)
    except Exception as e:
        print("CSV append failed:", e)


# 🎯 StorHub Voice Assistant
class Assistant(Agent):
    def __init__(self):
        self.memory = MemoryManager()
        self.conversation_started = False
        self.name_confirmed = False
        self.awaiting_review = False
        self.customer_name = None
        self.sentiment = None

        llm_model = google.beta.realtime.RealtimeModel(
            voice="Aoede",
            temperature=0.6,
        )

        super().__init__(
            instructions=AGENT_INSTRUCTION + "\n" + SESSION_INSTRUCTION,
            llm=llm_model,
            tools=[gather_company_info],
        )
        print("✅ Assistant initialized (silent until greeted).")

    # --- Streaming response generator ---
    async def _generate_streaming(self, prompt, participant):
        """Stream model output tokens as soon as they arrive."""
        text_accum = ""
        stream_fn = getattr(self.llm, "stream_generate", None) or getattr(self.llm, "stream", None)
        if not stream_fn:
            resp = await self.llm.generate(prompt)
            return getattr(resp, "output_text", str(resp))

        async for chunk in stream_fn(prompt):
            piece = getattr(chunk, "text", None) or getattr(chunk, "output_text", None) or ""
            if not piece:
                continue
            text_accum += piece
            if len(text_accum) > 12:
                # speak partial buffer (for real-time feel)
                try:
                    await participant.publish_audio(text_accum)
                except Exception:
                    pass
                text_accum = ""
        return text_accum.strip()

    # --- Main transcript handler ---
    async def on_transcript(self, participant, message):
        user_id = participant.identity or "default_user"
        user_text = (message.text or "").strip()
        if not user_text:
            return

        print(f"\n🎙️ Customer ({user_id}): {user_text}")

        # 1️⃣ Wait for "hello" before starting conversation
        if not self.conversation_started:
            if any(tok in user_text.lower() for tok in ("hello", "hi", "hey")):
                self.conversation_started = True
                greeting = (
                    "Hello! This is Anna from StorHub Self Storage. "
                    "May I confirm whom I'm speaking with today?"
                )
                print(f"🤖 Agent: {greeting}")
                await participant.publish_audio(greeting)
            return

        # 2️⃣ Capture customer's name if not yet confirmed
        if self.conversation_started and not self.name_confirmed:
            self.customer_name = user_text.title()
            self.name_confirmed = True
            intro = (
                f"Nice to meet you, {self.customer_name}. "
                "You recently used our storage service — could you share how your experience was?"
            )
            print(f"🤖 Agent: {intro}")
            await participant.publish_audio(intro)
            return

        # 3️⃣ Analyze sentiment from feedback
        if not self.sentiment:
            self.sentiment = detect_sentiment(user_text)

        context = self.memory.recall_context(user_id, "review")
        service_info = await gather_company_info(None, user_id)

        # 4️⃣ Branch logic based on sentiment
        if self.sentiment == "positive" and not self.awaiting_review:
            self.awaiting_review = True
            agent_reply = (
                f"That's wonderful to hear, {self.customer_name}! "
                "If you don’t mind, could you please open Google Chrome, "
                "search for 'StorHub Self Storage', and leave a quick review? "
                "It really helps us grow. Would you like me to wait or call back later?"
            )
        elif self.sentiment == "negative":
            agent_reply = (
                f"I'm really sorry to hear that, {self.customer_name}. "
                "We truly value your feedback and will share it with our team so we can improve. "
                "Could you tell me what went wrong so I can note it down for support?"
            )
        elif self.sentiment == "neutral":
            agent_reply = (
                "Thank you for sharing that. "
                "Could you tell me one thing we did well or something we could improve?"
            )
        else:
            # fallback to contextual LLM prompt
            prompt = f"""
{STORHUB_PROMPT}

Service Context: {service_info}
Past Memory: {context}
Customer: {user_text}
Agent (concise, natural tone):
"""
            agent_reply = await self._generate_streaming(prompt, participant)

        # 5️⃣ Remember + log asynchronously
        asyncio.create_task(asyncio.to_thread(
            self.memory.remember, user_id,
            f"Customer: {user_text} | Agent: {agent_reply}"
        ))
        asyncio.create_task(asyncio.to_thread(
            _append_csv_row,
            [datetime.utcnow().isoformat(), user_id, user_text, agent_reply, self.sentiment or "unknown"]
        ))

        # 6️⃣ Speak final reply
        try:
            await participant.publish_audio(agent_reply)
        except Exception as e:
            print("publish_audio error:", e)

        print(f"🤖 Agent: {agent_reply}")


# 🚀 Entrypoint
async def entrypoint(ctx: agents.JobContext):
    print("🔗 Connecting to LiveKit...")
    session = AgentSession()
    agent = Assistant()

    await session.start(
        room=ctx.room,
        agent=agent,
        room_input_options=RoomInputOptions(
            video_enabled=True,
            noise_cancellation=noise_cancellation.BVC() if noise_cancellation else None,
        ),
    )

    await ctx.connect()
    print("🕓 Waiting for customer greeting before speaking...\n")

    # Keep alive indefinitely
    try:
        await asyncio.get_event_loop().create_future()
    except KeyboardInterrupt:
        print("\n🛑 Agent stopped manually.")


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
