"""Optional offline planner. Only load an already cached, pinned checkpoint on a routed turn."""

from __future__ import annotations

import json
import re
import threading

from .planning import ToolCall

QWEN = "Qwen/Qwen3-0.6B"
REVISION = "c1899de289a04d12100db370d81485cdf75e47ca"
# Match tool_choice="required" as closely as a text generator allows. The prefix
# contains no function name, arguments, fixture fields or expected decision.
CALL_PREFIX = '<tool_call>\n{"name": "'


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


_lock = threading.Lock()
_model: Qwen | None = None


def propose_local(messages: list[dict], tools: list[dict]) -> ToolCall:
    global _model
    # Avoid duplicate multi-GB loads and concurrent generations in the same API worker.
    with _lock:
        if _model is None:
            _model = Qwen()
        return _model(messages, tools, {})
