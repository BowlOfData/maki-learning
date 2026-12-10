"""Chapter 5: structured output, the model fills in a form instead of writing free text.

Run it with:  python ch05_structured_output/scout.py "python"
Step 1 (plain Python): find a story on Hacker News and fetch the page as Markdown.
Step 2 (model): check the page and list its key points, as a PageCheck object.
Step 3 (model): write the brief, as a Brief object.
Plain code then turns the two objects into Markdown, and the JSON is ready for other programs.
Needs Ollama: the schema is sent to Ollama, which holds the reply to its fields and types.
"""
import json
import os
import sys
from typing import Annotated

from pydantic import BaseModel, Field

from maki import init_backend
from maki.plugins.web_search import WebSearch
from maki.plugins.web_to_md import WebToMd
from maki.structured import StructuredOutputError, generate_structured

DEFAULT_SPEC = "ollama:qwen3.5:4b"   # 3.4 GB. Bigger machine: "ollama:gemma4:26b".


def make_backend(spec=None):
    """The model Scout talks to. Structured output needs Ollama in this chapter."""
    spec = spec or os.environ.get("SCOUT_BACKEND", DEFAULT_SPEC)
    if spec.split(":")[0] != "ollama":
        sys.exit("Chapter 5 needs Ollama: generate_structured sends its schema through Ollama.")
    return init_backend(spec, think=False)


MAX_PAGE_CHARS = 6000   # a small model reads a small page
SCRATCH_FILE = ".scout_page.md"


class PageCheck(BaseModel):
    """What the model must return after reading the page. It fills the fields in this order,
    so it lists what the page says before it decides whether the page matches the title."""
    key_points: list[str] = Field(max_length=5, description="Up to five facts from the page")
    matches_title: bool = Field(description="False for a login wall, a cookie notice or another story")


Sentence = Annotated[str, Field(max_length=200, pattern=r"^[^-*#]")]   # prose, not a bullet
Tag = Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]   # "local-llm", not "#LocalLLM"


class Brief(BaseModel):
    """The brief, field by field."""
    headline: str = Field(max_length=90)
    sentences: list[Sentence] = Field(min_length=3, max_length=3)
    tags: list[Tag] = Field(min_length=1, max_length=3)


def gather(topic):
    """Step 1, as in chapter 4: the first story with a readable page, as (title, url, markdown)."""
    for item in WebSearch().search_hackernews(topic, max_results=5):
        page = WebToMd().fetch_and_convert_to_md(item["url"], output_file=SCRATCH_FILE)
        if os.path.exists(SCRATCH_FILE):
            os.remove(SCRATCH_FILE)
        if page.get("success") and page.get("content"):
            return item["title"], item["url"], page["content"][:MAX_PAGE_CHARS]
    return None


def main(topic="python", backend=None):
    model = backend or make_backend()   # first, so a wrong server stops before any download
    found = gather(topic)
    if found is None:
        print(f"No readable story found for {topic!r} this week.")
        return None
    title, url, markdown = found

    try:
        check = generate_structured(
            model, PageCheck, f"Page title: {title}\n\n{markdown}",
            system="You read web pages. Use only the page.").value
        if not check.matches_title:
            print(f"Skipped {url}: the page did not match its title.")
            return None
        points = "\n".join(check.key_points)   # plain lines: bullets here come back as bullets
        result = generate_structured(
            model, Brief, f"Title: {title}\n\nKey points:\n{points}",
            system=("Write a brief for a busy developer: a headline, three short sentences, "
                    "and up to three lowercase tags."))
    except StructuredOutputError as err:
        print(f"The model gave no valid answer after {err.attempts} tries:\n{err.errors[-1]}")
        return None

    brief = result.value
    print(f"# {brief.headline}\n\n{' '.join(brief.sentences)}\n\n"
          f"Tags: {', '.join(brief.tags)}\nSource: {url}")
    print(f"(valid on attempt {result.attempts})")
    data = {**brief.model_dump(), "source": url}
    print(json.dumps(data, indent=2, ensure_ascii=False))
    return data


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "python")
