"""Chapter 1: check that your machine is ready before you write any code.

Run it with:  python ch01_setup/check_setup.py
It checks three things: Maki is installed, Ollama is running, and the model is pulled.
"""
import json
import sys
import urllib.request
from importlib.metadata import PackageNotFoundError, version

MODEL = "qwen3.5:4b"
OLLAMA_TAGS = "http://localhost:11434/api/tags"


def maki_version():
    try:
        return version("maki-framework")
    except PackageNotFoundError:
        return None


def pulled_models(tags_json):
    """Names of the models Ollama has pulled, from its /api/tags response."""
    return {m["name"] for m in tags_json.get("models", [])}


def check(model=MODEL, fetch_tags=None):
    """Return a list of (ok, message) lines. `fetch_tags` is replaceable for tests."""
    lines = []
    v = maki_version()
    lines.append((v is not None, f"maki-framework {v}" if v else
                  "maki-framework is not installed: pip install maki-framework==0.6.0"))
    try:
        tags = (fetch_tags or _fetch_tags)()
    except OSError:
        lines.append((False, "Ollama is not running: install it from ollama.com and start it"))
        return lines
    lines.append((True, "Ollama is running"))
    have = model in pulled_models(tags)
    lines.append((have, f"model {model} is pulled" if have else f"pull the model: ollama pull {model}"))
    return lines


def _fetch_tags():
    with urllib.request.urlopen(OLLAMA_TAGS, timeout=3) as r:
        return json.load(r)


def main():
    lines = check()
    for ok, msg in lines:
        print(("ok   " if ok else "FIX  ") + msg)
    return 0 if all(ok for ok, _ in lines) else 1


if __name__ == "__main__":
    sys.exit(main())
