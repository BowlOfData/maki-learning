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


CHAPTERS = [("ch02_first_agent", "ch02"), ("ch03_search_tool", "ch03"), ("ch04_pipeline", "ch04")]


def test_default_model_is_ollama_with_thinking_off(monkeypatch):
    """A real run on qwen3.5:4b leaked its reasoning into chapter 4's output until
    think=False was set. Keep it set on the default Ollama backend."""
    from maki import MakiLLama
    monkeypatch.delenv("SCOUT_BACKEND", raising=False)
    for folder, name in CHAPTERS:
        backend = load(folder, name + "a").make_backend()
        assert isinstance(backend, MakiLLama)
        assert backend.model == "qwen3.5:4b" and backend.think is False


def test_llamacpp_and_vllm_are_chosen_by_name(monkeypatch):
    from maki import MakiLlamaCpp, MakiVllm
    for folder, name in CHAPTERS:
        mod = load(folder, name + "b")
        assert isinstance(mod.make_backend("llamacpp"), MakiLlamaCpp)   # no think option there
        vllm = mod.make_backend("vllm:Qwen/Qwen2.5-1.5B-Instruct")
        assert isinstance(vllm, MakiVllm) and vllm.model == "Qwen/Qwen2.5-1.5B-Instruct"
    monkeypatch.setenv("SCOUT_BACKEND", "llamacpp")
    assert isinstance(load("ch02_first_agent", "ch02c").make_backend(), MakiLlamaCpp)


def test_ch02_runs_against_an_openai_style_server():
    """llama.cpp and vLLM both serve an OpenAI-style API. A stand-in server proves the Maki
    side end to end; it does not prove llama.cpp or vLLM themselves."""
    import json
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append((self.path, body["model"]))
            reply = json.dumps({"id": "x", "object": "chat.completion", "created": 0,
                                "model": body["model"],
                                "choices": [{"index": 0, "finish_reason": "stop",
                                             "message": {"role": "assistant",
                                                         "content": "Served by the stand-in."}}],
                                "usage": {"prompt_tokens": 1, "completion_tokens": 1,
                                          "total_tokens": 2}}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(reply)))
            self.end_headers()
            self.wfile.write(reply)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        # Maki reads these URLs when it is imported, so run the script as a reader would:
        # a fresh process with the environment set.
        import os
        import subprocess
        import sys
        url = f"http://127.0.0.1:{server.server_port}/v1"
        for spec in ("llamacpp", "vllm:my-model"):
            env = {**os.environ, "SCOUT_BACKEND": spec,
                   "MAKI_LLAMACPP_BASE_URL": url, "MAKI_VLLM_BASE_URL": url}
            run = subprocess.run([sys.executable, str(ROOT / "ch02_first_agent" / "scout.py")],
                                 env=env, capture_output=True, text=True, timeout=60)
            assert run.returncode == 0, run.stderr[-500:]
            assert "Served by the stand-in." in run.stdout
        assert any(model == "my-model" for _, model in seen)
        assert all(path.endswith("/chat/completions") for path, _ in seen)
    finally:
        server.shutdown()


def test_ch01_checks_the_chosen_server():
    spec = importlib.util.spec_from_file_location(
        "check_setup2", ROOT / "ch01_setup" / "check_setup.py")
    cs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cs)
    ok = cs.check(provider="llamacpp", fetch_models=lambda url: {"data": []})
    assert ok[-1][0] and "llama.cpp is answering" in ok[-1][1]

    def down(url):
        raise OSError("refused")
    bad = cs.check(provider="vllm", fetch_models=down)
    assert not bad[-1][0] and "vllm serve" in bad[-1][1]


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


def test_ch04_leaves_no_page_files_behind(scripted, monkeypatch, tmp_path):
    from maki.plugins.web_search import WebSearch
    from maki.plugins.web_to_md import WebToMd
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(WebSearch, "search_hackernews", lambda self, q, max_results=10: [
        {"title": "Good story", "url": "https://example.com/good"}])

    def fetch_that_saves(self, url, output_file=None):
        assert output_file                      # we must name the file ourselves
        open(output_file, "w").write("# Good story\nBody.")   # the real plugin does this
        return {"success": True, "content": "# Good story\nBody.", "error": None}

    monkeypatch.setattr(WebToMd, "fetch_and_convert_to_md", fetch_that_saves)
    mod = load("ch04_pipeline", "ch04")
    mod.main("python", backend=scripted("- point", "A brief."))
    assert list(tmp_path.iterdir()) == []


def _stub_one_story(monkeypatch):
    from maki.plugins.web_search import WebSearch
    from maki.plugins.web_to_md import WebToMd
    monkeypatch.setattr(WebSearch, "search_hackernews", lambda self, q, max_results=10: [
        {"title": "Good story", "url": "https://example.com/good"}])
    monkeypatch.setattr(WebToMd, "fetch_and_convert_to_md", lambda self, url, output_file=None: {
        "success": True, "content": "# Good story\nBody.", "error": None})


PAGE_OK = '{"matches_title": true, "key_points": ["point one", "point two"]}'
BRIEF_OK = '{"headline": "Good story", "sentences": ["One.", "Two.", "Three."], "tags": ["python"]}'


def test_ch05_returns_validated_fields(scripted, monkeypatch):
    _stub_one_story(monkeypatch)
    backend = scripted(PAGE_OK, BRIEF_OK)
    data = load("ch05_structured_output", "ch05").main("python", backend=backend)
    assert data == {"headline": "Good story", "sentences": ["One.", "Two.", "Three."],
                    "tags": ["python"], "source": "https://example.com/good"}
    assert "point one\npoint two" in backend.prompts[1]         # key points reached the brief
    assert [k["response_format"]["title"] for k in backend.kwargs] == ["PageCheck", "Brief"]
    assert all(k["think"] is False for k in backend.kwargs)


def test_ch05_retries_an_invalid_brief(scripted, monkeypatch, capsys):
    _stub_one_story(monkeypatch)
    two_sentences = '{"headline": "x", "sentences": ["One.", "Two."], "tags": ["a"]}'
    backend = scripted(PAGE_OK, two_sentences, BRIEF_OK)
    assert load("ch05_structured_output", "ch05r").main("python", backend=backend)
    assert "sentences" in backend.prompts[2]                    # the error went back to the model
    assert "valid on attempt 2" in capsys.readouterr().out


def test_ch05_skips_a_page_that_does_not_match(scripted, monkeypatch, capsys):
    _stub_one_story(monkeypatch)
    backend = scripted('{"matches_title": false, "key_points": []}')
    assert load("ch05_structured_output", "ch05s").main("python", backend=backend) is None
    assert "did not match" in capsys.readouterr().out
    assert len(backend.prompts) == 1                            # no brief was asked for


def test_ch05_gives_up_after_three_tries(scripted, monkeypatch, capsys):
    _stub_one_story(monkeypatch)
    backend = scripted(PAGE_OK, "not json")
    assert load("ch05_structured_output", "ch05g").main("python", backend=backend) is None
    assert "no valid answer after 3 tries" in capsys.readouterr().out


def test_ch05_needs_ollama(monkeypatch):
    import pytest
    from maki import MakiLLama
    monkeypatch.delenv("SCOUT_BACKEND", raising=False)
    mod = load("ch05_structured_output", "ch05b")
    backend = mod.make_backend()
    assert isinstance(backend, MakiLLama) and backend.think is False
    with pytest.raises(SystemExit, match="needs Ollama"):
        mod.make_backend("llamacpp")


def test_ch05_rejects_hashtags_long_sentences_and_bullets():
    import pytest
    from pydantic import ValidationError
    Brief = load("ch05_structured_output", "ch05v").Brief
    with pytest.raises(ValidationError):
        Brief(headline="x", sentences=["a", "b", "c"], tags=["#LocalLLM"])
    with pytest.raises(ValidationError):
        Brief(headline="x", sentences=["a" * 201, "b", "c"], tags=["llm"])
    with pytest.raises(ValidationError):
        Brief(headline="x", sentences=["- a", "b", "c"], tags=["llm"])   # a bullet, not prose
    assert Brief(headline="x", sentences=["It’s fast.", "b", "c"], tags=["local-llm"])


def test_ch05_json_keeps_non_ascii(scripted, monkeypatch, capsys):
    _stub_one_story(monkeypatch)
    brief = '{"headline": "It’s fast", "sentences": ["One.", "Two.", "Three."], "tags": ["python"]}'
    load("ch05_structured_output", "ch05j").main("python", backend=scripted(PAGE_OK, brief))
    assert '"headline": "It’s fast"' in capsys.readouterr().out
