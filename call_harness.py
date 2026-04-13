import asyncio
import os
from dotenv import load_dotenv
from livekit import agents
from agent import entrypoint

# Load environment variables
load_dotenv()

async def main():
    """
    Launches the memory-enabled LiveKit agent for the StorHub demo.
    """
    print("🚀 Launching LiveKit voice agent (memory-enabled)...")

    livekit_url = os.getenv("LIVEKIT_URL")
    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")

    if not all([livekit_url, api_key, api_secret]):
        print("❌ Missing LiveKit credentials. Please check your .env file.")
        return

    print(f"🌐 LiveKit URL: {livekit_url}")
    print(f"🔑 API key: {api_key[:6]}********")
    print("🧠 Memory + Realtime Voice Agent starting...")

    worker_opts = agents.WorkerOptions(
        entrypoint_fnc=entrypoint,
        ws_url=livekit_url,
        api_key=api_key,
        api_secret=api_secret
    )

    try:
        await agents.cli.run_app(worker_opts)
    except KeyboardInterrupt:
        print("\n🛑 Stopped manually.")
    except Exception as e:
        print(f"⚠️ Error running agent: {e}")


if __name__ == "__main__":
    asyncio.run(main())
