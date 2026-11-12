"""Chapter 1: check that your machine is ready before you write any code.

Run it with:  python ch01_setup/check_setup.py
It checks three things: Maki is installed, Ollama is running, and the model is pulled.
If you use llama.cpp or vLLM (SCOUT_BACKEND=llamacpp), it checks that the server answers.
"""
import json
import os
import sys
import urllib.request
from importlib.metadata import PackageNotFoundError, version

MODEL = "qwen3.5:4b"
OLLAMA_TAGS = "http://localhost:11434/api/tags"
SERVERS = {   # provider -> (name, default URL of its OpenAI-style API, how to start it)
    "llamacpp": ("llama.cpp", os.environ.get("MAKI_LLAMACPP_BASE_URL", "http://127.0.0.1:8080/v1"),
                 "start it with: llama serve -hf <model>"),
    "vllm": ("vLLM", os.environ.get("MAKI_VLLM_BASE_URL", "http://127.0.0.1:8000/v1"),
             "start it with: vllm serve <model>"),
}


def maki_version():
    try:
        return version("maki-framework")
    except PackageNotFoundError:
        return None


def pulled_models(tags_json):
    """Names of the models Ollama has pulled, from its /api/tags response."""
    return {m["name"] for m in tags_json.get("models", [])}


def check(model=MODEL, fetch_tags=None, provider=None, fetch_models=None):
    """Return a list of (ok, message) lines. The fetch arguments are replaceable for tests."""
    lines = []
    v = maki_version()
    lines.append((v is not None, f"maki-framework {v}" if v else
                  "maki-framework is not installed: pip install maki-framework"))
    provider = provider or os.environ.get("SCOUT_BACKEND", "ollama").split(":")[0]
    if provider in SERVERS:
        name, url, how = SERVERS[provider]
        try:
            (fetch_models or _fetch_models)(url)
        except OSError:
            lines.append((False, f"{name} is not answering at {url}: {how}"))
        else:
            lines.append((True, f"{name} is answering at {url}"))
        return lines
    try:
        tags = (fetch_tags or _fetch_tags)()
    except OSError:
        lines.append((False, "Ollama is not running: install it from ollama.com and start it"))
        return lines
    lines.append((True, "Ollama is running"))
    have = model in pulled_models(tags)
    lines.append((have, f"model {model} is pulled" if have else f"pull the model: ollama pull {model}"))
    return lines


def _fetch_models(base_url):
    with urllib.request.urlopen(base_url.rstrip("/") + "/models", timeout=3) as r:
        return json.load(r)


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
