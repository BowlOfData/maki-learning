"""A scripted stand-in for an LLM, so every chapter runs offline in CI."""
import time

import pytest
from maki.backend import LLMBackend
from maki.objects import LLMResponse


class ScriptedBackend(LLMBackend):
    """Returns the given replies in order, then repeats the last one."""

    def __init__(self, *replies):
        self.model = "scripted"
        self.temperature = 0.0
        self._replies = list(replies) or ["ok"]
        self.prompts = []
        self.kwargs = []   # what each chat() call was given (schema, think, system)

    def chat(self, prompt, history=None, **kwargs):
        self.kwargs.append(kwargs)
        return self.request(prompt)

    def request(self, prompt):
        self.prompts.append(prompt)
        text = self._replies.pop(0) if len(self._replies) > 1 else self._replies[0]
        return LLMResponse(content=text, model=self.model, prompt_tokens=0,
                           completion_tokens=0, total_tokens=0,
                           elapsed_seconds=0.0)


@pytest.fixture
def scripted():
    return ScriptedBackend
