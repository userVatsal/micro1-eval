"""Model providers.

Model spec format: ``<provider>:<model_id>``

  anthropic:claude-opus-5-5         needs ANTHROPIC_API_KEY
  openai:gpt-5                      needs OPENAI_API_KEY
  google:gemini-2.5-pro             needs GEMINI_API_KEY (or GOOGLE_API_KEY)
  openrouter:<vendor>/<model>       needs OPENROUTER_API_KEY (one key, many vendors)
  mock:oracle | mock:trap | mock:noformat   offline, no key (pipeline/grader checks only)

Every call returns a dict with the response text and the EFFECTIVE settings
used (e.g. if a reasoning model rejects temperature=0, we retry with the
provider default and record that), so the results are honest about settings.
"""

from __future__ import annotations

import json
import os
import time

SYSTEM_PROMPT = (
    "You are an expert quantitative finance practitioner. Solve the problem carefully. "
    "You may show concise working. The FINAL line of your response must be a single JSON "
    'object of the form {"answer": ...} exactly as the question specifies, using plain JSON '
    "numbers (no units, percent signs or thousands separators)."
)

KEY_ENV = {
    "anthropic": ["ANTHROPIC_API_KEY"],
    "openai": ["OPENAI_API_KEY"],
    "google": ["GEMINI_API_KEY", "GOOGLE_API_KEY"],
    "openrouter": ["OPENROUTER_API_KEY"],
    "mock": [],
}


def parse_spec(spec: str) -> tuple[str, str]:
    if ":" not in spec:
        raise ValueError(f"model spec must look like provider:model, got {spec!r}")
    provider, model = spec.split(":", 1)
    if provider not in KEY_ENV:
        raise ValueError(f"unknown provider {provider!r}; choose from {list(KEY_ENV)}")
    return provider, model


def has_key(provider: str) -> bool:
    envs = KEY_ENV[provider]
    return not envs or any(os.getenv(e) for e in envs)


class Caller:
    def __init__(self, spec: str, temperature: float = 0.0, max_tokens: int = 16000,
                 thinking_budget: int = 0):
        self.spec = spec
        self.provider, self.model = parse_spec(spec)
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.thinking_budget = thinking_budget
        self._client = None

    # ------------------------------------------------------------------ clients
    def _get_client(self):
        if self._client is not None:
            return self._client
        if self.provider == "anthropic":
            import anthropic
            self._client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        elif self.provider == "openai":
            import openai
            self._client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        elif self.provider == "openrouter":
            import openai
            self._client = openai.OpenAI(api_key=os.environ["OPENROUTER_API_KEY"],
                                         base_url="https://openrouter.ai/api/v1")
        elif self.provider == "google":
            from google import genai
            key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
            self._client = genai.Client(api_key=key)
        return self._client

    # ------------------------------------------------------------------ calls
    def __call__(self, task: dict) -> dict:
        prompt = task["prompt"]
        t0 = time.time()
        if self.provider == "mock":
            out = self._mock(task)
        elif self.provider == "anthropic":
            out = self._anthropic(prompt)
        elif self.provider in ("openai", "openrouter"):
            out = self._openai(prompt)
        elif self.provider == "google":
            out = self._google(prompt)
        else:  # pragma: no cover
            raise ValueError(self.provider)
        out["latency_s"] = round(time.time() - t0, 2)
        return out

    def _anthropic(self, prompt: str) -> dict:
        client = self._get_client()
        kwargs = dict(model=self.model, max_tokens=self.max_tokens, system=SYSTEM_PROMPT,
                      messages=[{"role": "user", "content": prompt}])
        settings = {"max_tokens": self.max_tokens}
        if self.thinking_budget:
            kwargs["thinking"] = {"type": "enabled", "budget_tokens": self.thinking_budget}
            settings["thinking_budget"] = self.thinking_budget
            settings["temperature"] = "default (required with extended thinking)"
        else:
            kwargs["temperature"] = self.temperature
            settings["temperature"] = self.temperature
        try:
            resp = client.messages.create(**kwargs)
        except Exception as e:  # some newer models reject explicit temperature
            if "temperature" in str(e).lower() and "temperature" in kwargs:
                kwargs.pop("temperature")
                settings["temperature"] = "provider default (model rejected explicit value)"
                resp = client.messages.create(**kwargs)
            else:
                raise
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        usage = {"input_tokens": resp.usage.input_tokens, "output_tokens": resp.usage.output_tokens}
        return {"text": text, "usage": usage, "settings": settings,
                "model_reported": getattr(resp, "model", self.model),
                "stop_reason": getattr(resp, "stop_reason", None)}

    def _openai(self, prompt: str) -> dict:
        client = self._get_client()
        kwargs = dict(model=self.model,
                      messages=[{"role": "system", "content": SYSTEM_PROMPT},
                                {"role": "user", "content": prompt}],
                      temperature=self.temperature)
        settings = {"temperature": self.temperature}
        token_key = "max_completion_tokens" if self.provider == "openai" else "max_tokens"
        kwargs[token_key] = self.max_tokens
        settings[token_key] = self.max_tokens
        try:
            resp = client.chat.completions.create(**kwargs)
        except Exception as e:  # reasoning models only accept the default temperature
            if "temperature" in str(e).lower():
                kwargs.pop("temperature")
                settings["temperature"] = "provider default (model rejected explicit value)"
                resp = client.chat.completions.create(**kwargs)
            else:
                raise
        choice = resp.choices[0]
        usage = {}
        if resp.usage:
            usage = {"input_tokens": resp.usage.prompt_tokens, "output_tokens": resp.usage.completion_tokens}
        return {"text": choice.message.content or "", "usage": usage, "settings": settings,
                "model_reported": getattr(resp, "model", self.model),
                "stop_reason": choice.finish_reason}

    def _google(self, prompt: str) -> dict:
        from google.genai import types
        client = self._get_client()
        cfg = types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT,
                                          temperature=self.temperature,
                                          max_output_tokens=self.max_tokens)
        resp = client.models.generate_content(model=self.model, contents=prompt, config=cfg)
        usage = {}
        um = getattr(resp, "usage_metadata", None)
        if um:
            usage = {"input_tokens": um.prompt_token_count, "output_tokens": um.candidates_token_count}
        return {"text": resp.text or "", "usage": usage,
                "settings": {"temperature": self.temperature, "max_output_tokens": self.max_tokens},
                "model_reported": getattr(resp, "model_version", self.model), "stop_reason": None}

    # ------------------------------------------------------------------ offline mocks
    def _mock(self, task: dict) -> dict:
        """Deterministic fake models used ONLY to test the pipeline and grader."""
        kind = self.model
        if kind == "oracle":
            ans = task["answer"]
        elif kind == "trap":
            if task["traps"]:
                name, val = next(iter(task["traps"].items()))
                if task["answer_type"] == "dict":
                    key = name.split(":", 1)[0]
                    ans = dict(task["answer"])
                    ans[key] = val
                else:
                    ans = val
            else:  # judgment task: flag every statement
                ans = list(range(1, 7))
        elif kind == "noformat":
            return {"text": "I think the answer is roughly what you'd expect.", "usage": {},
                    "settings": {}, "model_reported": "mock:noformat", "stop_reason": "mock"}
        else:
            raise ValueError(f"unknown mock {kind!r}")
        text = "Working omitted (mock model).\n" + json.dumps({"answer": ans})
        return {"text": text, "usage": {}, "settings": {"temperature": 0},
                "model_reported": f"mock:{kind}", "stop_reason": "mock"}
