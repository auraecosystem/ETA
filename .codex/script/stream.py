import asyncio

from openai_codex import ApprovalMode, AsyncCodex, Sandbox


async def main() -> None:
    async with AsyncCodex() as codex:
        thread = await codex.thread_start(
            sandbox=Sandbox.read_only,
            approval_mode=ApprovalMode.deny_all,
        )
        turn = await thread.turn("Explain Python list indexing in two sentences.")
        async for event in turn.stream():
            if event.method == "item/agentMessage/delta":
                print(event.payload.delta, end="", flush=True)
            elif event.method == "turn/completed":
                print("\nStatus:", event.payload.turn.status.value)
                if event.payload.turn.error:
                    print(event.payload.turn.error.message)


asyncio.run(main())
