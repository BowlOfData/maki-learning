# maki-learning

The code for the **Learning** course on [bowlofdata.net/learning/](https://bowlofdata.net/learning/):
build **Scout**, a small research assistant, with [Maki](https://github.com/BowlOfData/maki),
an open-source Python framework for multi-agent LLM applications.

Scout gathers stories from Hacker News, reads a page, and writes a short brief. It runs on a
local model through [Ollama](https://ollama.com), so you need **no API key**.

| Folder | What you build |
| --- | --- |
| `ch01_setup` | A check that Maki, Ollama and the model are ready |
| `ch02_first_agent` | Your first agent |
| `ch03_search_tool` | An agent that uses a tool (`web_search`) |
| `ch04_pipeline` | Plain code plus two agents: gather, read, write |
| `ch05_structured_output` | The model fills in a form: validated pydantic objects instead of free text (Ollama only) |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # the latest maki-framework, with pydantic
ollama pull qwen3.5:4b                   # 3.4 GB; pull it before you start
python ch01_setup/check_setup.py
python ch02_first_agent/scout.py
```

The package is `maki-framework` (the name `maki` on PyPI is a different project).
The default model is `qwen3.5:4b`, which runs on a modest laptop. With 32 GB of memory you can
try `gemma4:26b` by setting `SCOUT_BACKEND=ollama:gemma4:26b` (chapters 2-5). Small models make mistakes:
read the briefs, do not trust them.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests run offline. The model is a scripted stand-in and the network is stubbed, so they
check the wiring, not the quality of a real model's answers. A weekly workflow runs the
chapters against the latest `maki-framework` with a real small model, so a release that breaks
a chapter shows up within a week. The tests above also run against the latest release.

The course follows the latest Maki release. If a new release breaks a chapter, the chapter is
changed, not the version held back. MIT licensed.
