"""Chapter 3: give Scout a tool.

Run it with:  python ch03_search_tool/scout.py "python"
The web_search plugin needs no API key. Its search_hackernews method looks at
Hacker News stories from the current week.
"""
import sys

from maki import MakiLLama
from maki.agents import Agent

MODEL = "qwen3.5:4b"


def build_agent(backend=None):
    scout = Agent(
        name="Scout",
        maki_instance=backend or MakiLLama(model=MODEL, think=False),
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
