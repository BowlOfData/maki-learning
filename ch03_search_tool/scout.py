"""Chapter 3: give Scout a tool.

Run it with:  python ch03_search_tool/scout.py "python"
The web_search plugin needs no API key. Its search_hackernews method looks at
Hacker News stories from the current week.
"""
import os
import sys

from maki import init_backend
from maki.agents import Agent

DEFAULT_SPEC = "ollama:qwen3.5:4b"   # 3.4 GB. Bigger machine: "ollama:gemma4:26b".


def make_backend(spec=None):
    """The model Scout talks to, named by a "provider:model" string.

    Set SCOUT_BACKEND to use another server, for example "llamacpp" or
    "vllm:Qwen/Qwen2.5-1.5B-Instruct". Nothing else in the program changes.
    """
    spec = spec or os.environ.get("SCOUT_BACKEND", DEFAULT_SPEC)
    # think=False is an Ollama setting (explained in the chapter); other backends lack it.
    options = {"think": False} if spec.split(":")[0] == "ollama" else {}
    return init_backend(spec, **options)


def build_agent(backend=None):
    scout = Agent(
        name="Scout",
        maki_instance=backend or make_backend(),
        role="research assistant",
        instructions="Use the web_search tools to gather items, then answer briefly.",
    )
    scout.load_plugin("web_search")
    return scout


def main(topic="python", backend=None):
    scout = build_agent(backend)
    answer = scout.execute_task(
        f"Find 3 recent Hacker News stories about {topic}. List the title and url of each.",
        use_plugins=True,   # without this the agent never sees the tool
    )
    print(answer)
    return answer


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "python")
