from openai_codex import ApprovalMode, Codex, Sandbox

with Codex() as codex:
    thread = codex.thread_start(
        sandbox=Sandbox.read_only,
        approval_mode=ApprovalMode.deny_all,
    )
    print("Thread:", thread.id)
    first = thread.run("What does this Python function do? def first(items): return items[0]")
    print(first.final_response)
    second = thread.run("Which exception does it raise for an empty list?")
    print(second.final_response)
