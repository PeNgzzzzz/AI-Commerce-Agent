"""Optional real text planners for the shopping benchmark. No implicit API calls."""

from __future__ import annotations

from time import perf_counter

from backend.planning import TOOLS, ToolCall, openai_call, openai_completion
from backend.qwen import CALL_PREFIX, QWEN, REVISION, Qwen, parse_qwen

__all__ = ["CALL_PREFIX", "QWEN", "REVISION", "Meter", "Qwen", "download", "openai_provider", "parse_qwen"]


def download():
    from huggingface_hub import snapshot_download

    return snapshot_download(
        QWEN,
        revision=REVISION,
        token=False,
        allow_patterns=["*.safetensors", "*.json", "merges.txt", "chat_template.jinja"],
    )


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
