"""Chapter 2: your first agent.

Run it with:  python ch02_first_agent/scout.py
Needs Ollama running with the model pulled (see chapter 1).
"""
from maki import MakiLLama
from maki.agents import Agent

MODEL = "qwen3.5:4b"   # 3.4 GB. On a bigger machine try "gemma4:26b".


def build_agent(backend=None):
    """Scout, a research assistant. Pass a backend to swap the model."""
    return Agent(
        name="Scout",
        maki_instance=backend or MakiLLama(model=MODEL, think=False),
        role="research assistant",
        instructions="Answer in three short sentences. Say so when you are unsure.",
    )


def main(backend=None):
    scout = build_agent(backend)
    answer = scout.execute_task("In plain words, what is a multi-agent LLM application?")
    print(answer)
    return answer


if __name__ == "__main__":
    main()
