"""Every chapter runs offline: the model is scripted, the network is stubbed."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(folder, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / folder / "scout.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_ch01_reports_missing_model():
    spec = importlib.util.spec_from_file_location(
        "check_setup", ROOT / "ch01_setup" / "check_setup.py")
    cs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cs)
    lines = cs.check(fetch_tags=lambda: {"models": [{"name": "other:1b"}]})
    assert (True, "Ollama is running") in lines
    assert any(not ok and "ollama pull qwen3.5:4b" in msg for ok, msg in lines)
    lines = cs.check(fetch_tags=lambda: {"models": [{"name": "qwen3.5:4b"}]})
    assert all(ok for ok, _ in lines)


def test_ch02_first_agent(scripted):
    backend = scripted("A multi-agent app splits a job between specialised agents.")
    out = load("ch02_first_agent", "ch02").main(backend=backend)
    assert "specialised agents" in out
    assert "multi-agent LLM application" in backend.prompts[0]


def test_ch03_agent_calls_the_tool(scripted, monkeypatch):
    from maki.plugins.web_search import WebSearch
    seen = {}

    def fake_search(self, query, max_results=10):
        seen["query"] = query
        return [{"title": "Story", "url": "https://example.com/a", "snippet": "",
                 "source": "hn", "published": ""}]

    monkeypatch.setattr(WebSearch, "search_hackernews", fake_search)
    backend = scripted(
        'TOOL: {"plugin": "web_search", "method": "search_hackernews", '
        '"args": {"query": "rust", "max_results": 3}}',
        "1. Story - https://example.com/a",
    )
    out = load("ch03_search_tool", "ch03").main("rust", backend=backend)
    assert seen["query"] == "rust"          # the real tool loop ran our stub
    assert "https://example.com/a" in out


def test_ch04_pipeline(scripted, monkeypatch):
    from maki.plugins.web_search import WebSearch
    from maki.plugins.web_to_md import WebToMd
    monkeypatch.setattr(WebSearch, "search_hackernews", lambda self, q, max_results=10: [
        {"title": "Dead link", "url": "https://example.com/dead"},
        {"title": "Good story", "url": "https://example.com/good"}])

    def fake_fetch(self, url, output_file=None):
        ok = url.endswith("good")
        return {"success": ok, "content": "# Good story\nBody." if ok else "", "error": None}

    monkeypatch.setattr(WebToMd, "fetch_and_convert_to_md", fake_fetch)
    mod = load("ch04_pipeline", "ch04")
    backend = scripted("- point one", "A short brief.")
    out = mod.main("python", backend=backend)
    assert out.startswith("# Good story")             # skipped the dead link
    assert "A short brief." in out and "Made with Maki" in out
    assert "- point one" in backend.prompts[1]          # Reader's output reached Writer
    assert "Made with Maki" not in mod.main("python", backend=scripted("x", "y"), footer=False)


def test_ch04_no_story(scripted, monkeypatch, capsys):
    from maki.plugins.web_search import WebSearch
    monkeypatch.setattr(WebSearch, "search_hackernews", lambda self, q, max_results=10: [])
    assert load("ch04_pipeline", "ch04").main("zzz", backend=scripted("x")) is None
    assert "No readable story" in capsys.readouterr().out


def test_default_model_has_thinking_off():
    """A real run on qwen3.5:4b leaked its reasoning into chapter 4's output until
    think=False was set. Keep it set wherever the chapters build their own model."""
    assert load("ch02_first_agent", "ch02a").build_agent().maki.think is False
    assert load("ch03_search_tool", "ch03a").build_agent().maki.think is False
    src = (ROOT / "ch04_pipeline" / "scout.py").read_text()
    assert "MakiLLama(model=MODEL, think=False)" in src


def test_ch04_skips_a_page_that_does_not_match(scripted, monkeypatch, capsys):
    from maki.plugins.web_search import WebSearch
    from maki.plugins.web_to_md import WebToMd
    monkeypatch.setattr(WebSearch, "search_hackernews", lambda self, q, max_results=10: [
        {"title": "A story", "url": "https://example.com/x"}])
    monkeypatch.setattr(WebToMd, "fetch_and_convert_to_md",
                        lambda self, url, output_file=None: {"success": True, "content": "Log in"})
    backend = scripted("PAGE DOES NOT MATCH.")
    assert load("ch04_pipeline", "ch04b").main("x", backend=backend) is None
    assert len(backend.prompts) == 1              # the Writer never ran
    assert "did not match" in capsys.readouterr().out
