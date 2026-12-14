"""Optional real text planners for the shopping benchmark. No implicit API calls."""

from __future__ import annotations

import json
import re
from time import perf_counter

from backend.planning import TOOLS, ToolCall, openai_call, openai_completion

QWEN = "Qwen/Qwen3-0.6B"
REVISION = "c1899de289a04d12100db370d81485cdf75e47ca"
# Match tool_choice="required" as closely as a text generator allows. The prefix
# contains no function name, arguments, fixture fields or expected decision.
CALL_PREFIX = '<tool_call>\n{"name": "'


def download():
    from huggingface_hub import snapshot_download

    return snapshot_download(
        QWEN,
        revision=REVISION,
        token=False,
        allow_patterns=["*.safetensors", "*.json", "merges.txt", "chat_template.jinja"],
    )


def parse_qwen(text: str, call_id: str) -> ToolCall:
    """Accept exactly one template-delimited call. Shared validation checks arguments."""
    match = re.fullmatch(r"\s*<tool_call>\s*(.*?)\s*</tool_call>\s*", text, flags=re.DOTALL)
    if not match:
        raise ValueError("Expected one tool call")
    data = json.loads(match[1])
    if not isinstance(data, dict) or set(data) != {"name", "arguments"}:
        raise ValueError("Invalid function object")
    if not isinstance(data["name"], str) or not isinstance(data["arguments"], dict):
        raise TypeError("Invalid function fields")
    return ToolCall(data["name"], json.dumps(data["arguments"], allow_nan=False), call_id)


class Qwen:
    def __init__(self):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        opts = {"revision": REVISION, "local_files_only": True, "trust_remote_code": False}
        self.tokenizer = AutoTokenizer.from_pretrained(QWEN, **opts)
        self.model = AutoModelForCausalLM.from_pretrained(
            QWEN, dtype=torch.float32, use_safetensors=True, **opts
        ).eval()
        self.index = 0

    def __call__(self, messages, tools, usage):
        import torch

        template = self.tokenizer.apply_chat_template(
            messages,
            tools=tools,
            enable_thinking=False,
            add_generation_prompt=True,
            tokenize=False,
        )
        inputs = self.tokenizer(template + CALL_PREFIX, add_special_tokens=False, return_tensors="pt")
        length = inputs.input_ids.shape[-1]
        with torch.inference_mode():
            output = self.model.generate(**inputs, do_sample=False, max_new_tokens=128)
        tokens = output[0, length:]
        usage.update(input_tokens=length, output_tokens=len(tokens), cached_tokens=0)
        self.index += 1
        text = CALL_PREFIX + self.tokenizer.decode(tokens, skip_special_tokens=True)
        return parse_qwen(text, f"qwen-{self.index}")


def openai_provider(client):
    def propose(messages, tools, usage):
        try:
            response = openai_completion(client, messages, tools)
        except Exception as exc:
            # Configuration, authorization or quota errors cannot be repaired by a later turn.
            status = getattr(exc, "status_code", None)
            if status in {400, 401, 403, 404, 429}:
                raise RuntimeError(f"Stopping OpenAI evaluation after HTTP {status}.") from None
            raise
        if getattr(response, "usage", None) is not None:
            counts = response.usage
            usage.update(
                input_tokens=counts.prompt_tokens,
                output_tokens=counts.completion_tokens,
                cached_tokens=getattr(getattr(counts, "prompt_tokens_details", None), "cached_tokens", 0)
                or 0,
            )
        return openai_call(response)

    return propose


class Meter:
    """Record one row per actual model invocation, including failed attempts."""

    def __init__(self, generate, max_calls: int):
        self.generate = generate
        self.max_calls = max_calls
        self.calls = []

    def __call__(self, messages, tools) -> ToolCall:
        if len(self.calls) >= self.max_calls:
            raise RuntimeError("Planner call limit reached. No additional request was sent.")
        row = {"after_search": messages[-1]["role"] == "tool", "name": None}
        self.calls.append(row)
        start = perf_counter()
        try:
            call = self.generate(messages, tools, row)
            row["name"] = call.name if call.name in TOOLS else "unknown"
            return call
        except (ValueError, TypeError, IndexError, AttributeError):
            row["error"] = "invalid_output"
            raise
        except Exception:
            row["error"] = "provider"
            raise
        finally:
            row["ms"] = round((perf_counter() - start) * 1000, 3)
