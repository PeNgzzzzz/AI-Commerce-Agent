"""Structured observations paired with Qwen for conditional action prediction.

The model sees only this search session. Features describe supplied slots and
references, never scores from the rule policy, actual winners of the current
request, or results of a yet-to-be-executed search.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import (
    card_scope,
    clauses,
    conditions,
    grounding,
    ordinal,
    review,
    stock_intent,
    temporal,
)
from . import evidence as instructions
from .constraints import Constraints
from .policy import saved_index, scene
from .prices import CAP_USAGE, PRICE_NOUN, PRICE_REFERENCE
from .shopping_language import Request

CHECKPOINT = Path(__file__).with_name("data") / "context_policy.npz"
VERSION = "shopping-context-8"
REFERENCE_MARGIN = 3.0
TRANSFER_SLOTS = ("budget", "color", "stock", "brand")
ROLE_OUTPUTS = {
    "target": ["first", "last", "middle"],
    "action": ["recall", "redirect"],
    "source": ["current", "recall", "saved"],
    **{"keep_" + slot: ["no", "yes"] for slot in TRANSFER_SLOTS},
}
INTENT_OUTPUTS = {
    "target": ROLE_OUTPUTS["target"],
    "action": ROLE_OUTPUTS["action"],
    "independent": ["no", "yes"],
    "source": ROLE_OUTPUTS["source"],
    "binding": sorted(
        f"{key}_{action}" for key in ROLE_OUTPUTS["target"] for action in ROLE_OUTPUTS["action"]
    ),
    "anchor": ["card", "other", "task"],
    "extent": ["all", "fields"],
    "history": ["fourth", "oldest", "page", "previous", "second", "third", "unknown"],
    "reference": ["page", "search"],
    "operation": ["compare", "details", "list", "price", "rating", "unsure"],
    "compare_next": ["no", "yes"],
    "open_next": ["no", "yes"],
    **{"keep_" + slot: ["no", "yes"] for slot in TRANSFER_SLOTS},
}
OUTPUTS = (
    "route",
    "goal",
    "scope",
    "treatment",
    "comparison",
    "description",
    "target",
    *("keep_" + slot for slot in TRANSFER_SLOTS),
)
SCENES = (
    "start",
    "empty",
    "list",
    "photo",
    "pair",
    "focus",
    "priority",
    "repair",
    "product",
    "budget",
    "permission",
    "need_compare",
    "need_details",
    "need_similar",
    "need_cheaper",
)


@dataclass(frozen=True)
class Context:
    mode: str = "start"
    size: int = 0
    compared: tuple[int, ...] = ()
    focus: int | None = None
    winner: int | None = None
    criterion: str = ""
    photo: bool = False
    filters: Constraints = field(default_factory=Constraints)
    waiting: bool = False
    original: str = ""
    # (type, initial criterion, most recent criterion), newest inactive topic first.
    topics: tuple[tuple[str, str, str], ...] = ()
    opening: bool = False
    selection: bool = False
    # Only the transition classifier needs to distinguish a first page
    # from a continuation. The older networks keep their input dimensions.
    paged: bool = False

    @classmethod
    def observe(cls, state):
        return cls(
            mode=scene(state),
            size=len(state.visible),
            compared=state.compared,
            focus=state.focus,
            winner=state.winner,
            criterion=state.last_priority or "",
            photo=bool(state.search and state.search.image_embedding is not None),
            filters=state.topic_filters,
            waiting=state.continuation is not None,
            original=state.first_priority or state.last_priority or "",
            topics=tuple((t.article, t.first_priority or "", t.last_priority or "") for t in state.topics),
            opening=bool(state.opening),
            selection=bool(state.selection),
            paged=bool(state.visible) and len(state.seen) > len(state.visible),
        )

    def vector(self, message: str, vocabulary):
        # The slot parser extracts only literal evidence. All operations,
        # conditional branches and scope decisions are supervised outputs.
        req = Request.parse(message, vocabulary, self.size, self.mode, self.compared, interpret=False)
        return self.evidence(req, vocabulary)

    def evidence(self, req: Request, vocabulary):
        old, new = self.filters, req.on_page(self.filters).changes
        values = [self.mode == name for name in SCENES]
        values.extend(
            (
                self.photo,
                self.waiting,
                self.criterion == "price",
                self.criterion == "rating",
                self.focus is not None,
                self.winner is not None,
                self.focus is not None and self.focus == self.winner,
                len(self.compared) == 2,
                len(self.compared) == 3,
                self.size > 0,
                self.size == 3,
            )
        )
        for item in (
            self.focus,
            self.winner,
            *self.compared[:2],
            *([None] * max(0, 2 - len(self.compared))),
        ):
            values.extend(item == i for i in (1, 2, 3))
        for slot in ("subcategories", "colors", "brands"):
            before, now = getattr(old, slot), getattr(new, slot)
            values.extend(
                (
                    bool(before),
                    bool(now),
                    len(now) > 1,
                    bool(before & now),
                    bool(before and now and before.isdisjoint(now)),
                    bool(getattr(new, "excluded_" + slot)),
                )
            )
        values.extend(
            (
                old.in_stock,
                old.min_price is not None,
                old.max_price is not None,
                new.in_stock,
                new.min_price is not None,
                new.max_price is not None,
                req.invalid_budget,
                bool(req.clear),
                bool(req.carry),
                len(req.refs) == 1,
                len(req.refs) == 2,
                len(req.refs) >= 3,
            )
        )
        # Encode relations, not catalog IDs. A previously seen type can be
        # either the target of a return or the source of a single filter.
        named = vocabulary.topic_order(req.text, new.subcategories)
        saved = {article for article, _, _ in self.topics}
        values.extend(
            (
                self.original == "price",
                self.original == "rating",
                self.opening,
                self.selection,
                bool(saved),
                bool(named and req.names_active_topic(named[0], old.subcategories)),
                bool(named and req.names_active_topic(named[-1], old.subcategories)),
                bool(named and named[0] in saved),
                bool(named and named[-1] in saved),
            )
        )
        return np.asarray(values, dtype=np.float32)


def role_names(req, vocabulary, treatment):
    """Keep rejected mentions in their spoken position but out of the executable choices."""
    valid = vocabulary.topic_order(req.text, req.changes.subcategories)
    if 1 <= len(valid) <= 2 and req.changes.excluded_subcategories and treatment in {"redirect", "recall"}:
        order = vocabulary.topic_order(req.text, req.changes.subcategories, include_rejected=True)
        if len(order) == 3 and set(valid).issubset(order):
            return order, valid
    return valid, valid


def project_target(logits, order, valid):
    if order == valid:
        return logits
    by_name = dict(zip(order, ("first", "middle", "last"), strict=True))
    if len(valid) == 1:
        return {"first": logits[by_name[valid[0]]]}
    return {"first": logits[by_name[valid[0]]], "last": logits[by_name[valid[1]]]}


def role_evidence(context, req, vocabulary, treatment, *, order=None, anchor=False):
    """Relate ordered names to the active and saved searches, without catalog IDs."""
    names = order if order is not None else role_names(req, vocabulary, treatment)[0]
    transfer = len(names) == 1 and (anchor or treatment == "recall" or treatment.startswith("carry_"))
    # Three named categories cannot identify a unique donor/recipient pair
    # for an all-filter transfer. Score the admissible joint actions before
    # the general treatment prediction can bypass the mention classifiers.
    category_choice = len(names) == 3 and (
        treatment in {"redirect", "recall"} or (treatment == "carry_filters" and not req.carry)
    )
    if not transfer and not category_choice:
        return None
    saved = {article for article, _, _ in context.topics}
    pad = [False] * (3 - len(names))
    return np.asarray(
        [req.names_active_topic(name, context.filters.subcategories) for name in names]
        + pad
        + [name in saved for name in names]
        + pad
        + [bool(context.topics), transfer],
        dtype=np.float32,
    )


def network(width, facts, outputs, token_width):
    """Attend to local evidence as well as the whole request and session state."""
    import torch
    from torch import nn

    class ContextNetwork(nn.Module):
        def __init__(self):
            super().__init__()
            self.text = nn.Sequential(nn.Dropout(0.22), nn.Linear(width, 256))
            self.context = nn.Linear(facts, 256, bias=False)
            self.token = nn.Sequential(nn.Linear(token_width, 64), nn.GELU())
            self.attention = nn.Linear(64, 4, bias=False)
            # Start with state-independent attention. Matching replies to different
            # open questions teaches each head where to look in the same wording.
            self.queries = nn.Parameter(torch.zeros(facts, 64 * 4))
            self.fuse = nn.Sequential(nn.Dropout(0.20), nn.Linear(256 + 4 * 64 + facts, 192), nn.GELU())
            self.predict = nn.Sequential(nn.Dropout(0.12), nn.Linear(192 + facts, outputs))

        def forward(self, vectors, observed, tokens, lengths):
            facts = observed * 2.5
            hidden = torch.nn.functional.gelu(self.text(vectors) + self.context(facts))
            # A comparison or description can occupy just a few tokens in a long
            # utterance. Learn separate attention distributions for these cues.
            local = self.token(tokens.float() / 24)
            mask = torch.arange(tokens.shape[1])[None, :] >= lengths[:, None]
            queries = (facts @ self.queries).view(len(facts), 64, 4)
            scores = self.attention(local) + torch.bmm(local, queries) / (local.shape[-1] ** 0.5)
            scores = scores.masked_fill(mask[..., None], -torch.inf)
            pooled = torch.bmm(scores.softmax(dim=1).transpose(1, 2), local)
            fuse = self.fuse(torch.cat((hidden, pooled.flatten(1), facts), dim=1))
            return self.predict(torch.cat((fuse, facts), dim=1))

    return ContextNetwork()


SPAN_ROLES = review.TARGETS
SPAN_ACTIONS = ("recall", "redirect")
SPAN_SOURCES = ("current", "saved", "recall", "literal")


def named_spans(text, vocabulary):
    """Locate catalog nouns without selecting a target or interpreting their verbs."""
    from .shopping_language import (
        _ZH_ITEMS,
        _ZH_PATTERN,
        TOP_COUNT,
        TOP_RATING,
    )

    # Keep offsets in the original text, including the hyphen in T-shirts.
    # The catalog vocabulary already resolves singular/plural and family aliases.
    words = list(re.finditer(r"[a-zA-Z0-9]+", text))
    normalized = " ".join(m[0].lower() for m in words)
    places = []
    units = [m.span() for pattern in (PRICE_NOUN, CAP_USAGE) for m in pattern.finditer(text)]
    for match in vocabulary.topic_pattern.finditer(normalized):
        # "Top two" and "top-rated" describe results. They are not a
        # fourth product type. Use the same expressions as the parser.
        if match[0] == "top" and (
            TOP_COUNT.match(normalized, match.start()) or TOP_RATING.match(normalized, match.start())
        ):
            continue
        i = normalized.count(" ", 0, match.start())
        j = i + match[0].count(" ")
        if any(lo <= words[i].start() and words[j].end() <= hi for lo, hi in units):
            continue
        places.append((words[i].start(), words[j].end(), vocabulary.topics[match[0]]))
    for match in _ZH_PATTERN.finditer(text.lower()):
        name = vocabulary.topics.get(_ZH_ITEMS.get(match[0]))
        if name:
            places.append((*match.span(), name))
    return sorted(places)


def token_spans(mentions, offsets, prefix):
    """Return inclusive token intervals. A token may cover part of a Chinese character."""
    result = []
    for start, end, _ in mentions:
        indices = [i for i, (a, b) in enumerate(offsets) if b > prefix + start and a < prefix + end]
        if not indices:
            return None
        result.append((indices[0], indices[-1]))
    return result


def span_network(width, outputs=2):
    """Score each noun with shared weights and a relative attention bias."""
    import torch
    from torch import nn

    class SpanNetwork(nn.Module):
        def __init__(self):
            super().__init__()
            self.local = nn.Sequential(nn.Linear(width, 64), nn.GELU())
            self.keys = nn.Linear(64, 6, bias=False)
            self.bias = nn.Embedding(33, 6)
            # Initialize heads on short and long left/right neighborhoods,
            # the noun itself and the utterance. Every weight is trainable.
            with torch.no_grad():
                distance = torch.arange(-16, 17)[:, None]
                centers = torch.tensor([-6, -2, 0, 2, 6, 0])
                widths = torch.tensor([4, 2, 1, 2, 4, 100])
                self.bias.weight.copy_(-torch.abs(distance - centers) / widths)
            self.score = nn.Sequential(
                nn.Dropout(0.2), nn.Linear(6 * 64, 96), nn.GELU(), nn.Dropout(0.15), nn.Linear(96, outputs)
            )

        def forward(self, tokens, lengths, spans, *, with_attention=False):
            position = torch.arange(tokens.shape[1])[None, None, :]
            delta = (position - spans[:, :, :1]).clamp(max=0) + (position - spans[:, :, 1:]).clamp(min=0)
            local = self.local(tokens.float() / 24)
            weights = self.keys(local)[:, None] + self.bias(delta.clamp(-16, 16) + 16)
            weights = weights.masked_fill((position >= lengths[:, None, None])[..., None], -torch.inf)
            weights = weights.softmax(dim=2)
            pooled = torch.bmm(weights.transpose(2, 3).flatten(1, 2), local)
            scores = self.score(pooled.reshape(len(spans), spans.shape[1], -1))
            if with_attention:
                return scores, weights[:, 0, :, -1]
            return scores

    return SpanNetwork()


class ContextReadout:
    def __init__(self, base_digest, path=CHECKPOINT):
        import torch

        with np.load(path, allow_pickle=False) as data:
            if (
                not {*OUTPUTS, "version", "base", "scale", "shape", "seeds"}.issubset(data.files)
                or data["version"].item() != VERSION
                or data["base"].item() != base_digest
            ):
                raise ValueError("Mismatched context and Qwen checkpoints")
            self.outputs = {head: data[head].tolist() for head in OUTPUTS}
            self.scale = float(data["scale"].item())
            seeds = data["seeds"].tolist()
            if not seeds or len(seeds) != len(set(seeds)):
                raise ValueError("Expected distinct context seeds")
            self.members = [network(*data["shape"].tolist()) for _ in seeds]
            keys = self.members[0].state_dict()
            if not set(keys).issubset(data.files):
                raise ValueError("Incomplete context checkpoint")
            weights = {k: torch.from_numpy(data[k].astype(np.float32)) for k in keys}
            if any(w.shape != (len(seeds), *keys[k].shape) for k, w in weights.items()):
                raise ValueError("Inconsistent context ensemble")
            for i, member in enumerate(self.members):
                member.load_state_dict({k: w[i] for k, w in weights.items()})
                member.eval()

            self.roles = self._load(data, base_digest, "roles", ROLE_OUTPUTS)
            self.intent = self._load(data, base_digest, "intent", INTENT_OUTPUTS, seeds)
            self.spans = {
                3: self._load_spans(data, seeds, "span.", SPAN_ROLES, SPAN_ACTIONS),
                1: self._load_spans(data, seeds, "owner.", ("single",), SPAN_SOURCES),
            }
        self.review = []
        self.nouns = []
        self.switches = []
        self.directions = []
        self.programs = []
        self.groundings = []
        self.conditions = []
        self.timing = []
        self.clauses = []
        self.instructions = []
        self.permissions = []
        self.displays = []
        self.orders = []
        self.purpose = None
        self.descriptions = None
        self.attributes = None
        self.category = None
        if path == CHECKPOINT:
            import hashlib

            with np.load(ordinal.CHECKPOINT, allow_pickle=False) as extra:
                if extra["parent"].item() != hashlib.sha256(path.read_bytes()).hexdigest():
                    raise ValueError("Ordinal readout requires the same context checkpoint")
                self.spans[0] = self._load_spans(extra, seeds, "ordinal.", ordinal.ROLES, ordinal.TAGS)
                if not self.spans[0]:
                    raise ValueError("Missing ordinal readout")
            with np.load(review.CHECKPOINT, allow_pickle=False) as extra:
                if extra["parent"].item() != hashlib.sha256(ordinal.CHECKPOINT.read_bytes()).hexdigest():
                    raise ValueError("Review classifier requires the matching ordinal checkpoint")
                self.review = self._load_spans(extra, seeds, "review.", ("request",), review.TAGS)
                self.nouns = self._load_spans(extra, seeds, "noun.", SPAN_ROLES, ("requested",))
                self.origins = self._load_spans(extra, seeds, "origin.", ("request",), review.ORIGINS)
                self.switches = self._load_spans(extra, seeds, "switch.", ("request",), review.SWITCHES)
                self.directions = self._load_spans(
                    extra, seeds, "direction.", ("request",), review.DIRECTIONS
                )
                if "directions" in extra and not self.directions:
                    raise ValueError("Missing two-category classifier")
                self.programs = self._load_spans(
                    extra, seeds, "request.", ("request",), review.PROGRAM_LABELS
                )
                if "requests" in extra and not self.programs:
                    raise ValueError("Missing request classifier")
                self.conditions = self._load_spans(
                    extra, seeds, "condition.", ("request",), conditions.TAGS
                )
                if "conditions" in extra and not self.conditions:
                    raise ValueError("Missing field classifier")
                self.timing = self._load_spans(extra, seeds, "timing.", ("request",), temporal.TAGS)
                if "timing_count" in extra and not self.timing:
                    raise ValueError("Missing page and preference classifier")
                self.clauses = self._load_spans(extra, seeds, "clause.", ("request",), clauses.TAGS)
                if "clauses" in extra and not self.clauses:
                    raise ValueError("Missing clause classifier")
                self.instructions = self._load_spans(
                    extra, seeds, "instruction.", ("request",), instructions.TAGS
                )
                if "instructions" in extra and not self.instructions:
                    raise ValueError("Missing instruction classifier")
                self.permissions = self._load_spans(
                    extra, seeds, "permission.", ("request",), stock_intent.TAGS
                )
                if any(
                    k.startswith("permission.") or k in {"permissions", "permission_sha256"}
                    for k in extra.files
                ) and (
                    not self.permissions or "permissions" not in extra or "permission_sha256" not in extra
                ):
                    raise ValueError("Incomplete stock permission classifier")
                self.displays = self._load_spans(extra, seeds, "display.", ("request",), card_scope.TAGS)
                if any(
                    k.startswith("display.") or k in {"displays", "display_sha256"} for k in extra.files
                ) and (not self.displays or "displays" not in extra or "display_sha256" not in extra):
                    raise ValueError("Incomplete display classifier")
                self.orders = self._load_spans(extra, seeds, "order.", ("request",), temporal.ORDER_TAGS)
                if "orders" in extra and not self.orders:
                    raise ValueError("Missing sequence classifier")
                self.groundings = self._load_spans(extra, seeds, "grounding.", ("request",), grounding.TAGS)
                if "groundings" in extra and not self.groundings:
                    raise ValueError("Missing grounding classifier")
                self.spans[2] = self._load_spans(
                    extra, seeds, "recipient.", ("first", "last"), ("recipient",)
                )
                if "recipients" in extra and not self.spans[2]:
                    raise ValueError("Missing recipient classifier")
                if self.groundings or "purposes" in extra:
                    if not {"purpose_weight", "purpose_labels", "purposes", "purpose_sha256"} <= set(
                        extra.files
                    ):
                        raise ValueError("Missing description classifier")
                    names = extra["purpose_labels"].tolist()
                    weight = extra["purpose_weight"].astype(np.float32)
                    if len(set(names)) != len(names) or weight.ndim != 2 or weight.shape[1] != len(names):
                        raise ValueError("Invalid description classifier")
                    self.purpose = (names, weight)
                    self.descriptions = self._recognizer(extra, weight, "description")
                    self.attributes = self._recognizer(extra, weight, "attribute")
                    if any(k.startswith("category_") for k in extra.files):
                        if not self.attributes or not {
                            "category_examples",
                            "category_sha256",
                            "category_weight",
                        } <= set(extra.files):
                            raise ValueError("Incomplete category classifier")
                        self.category = extra["category_weight"].astype(np.float32)
                        if self.category.shape != weight.shape or not np.isfinite(self.category).all():
                            raise ValueError("Incompatible conditional category weights")
                    if self.attributes and not self.descriptions:
                        raise ValueError("Missing description classifier for attribute model")
                if not self.review or not self.nouns or not self.origins or not self.switches:
                    raise ValueError("Missing review classifier")

    @staticmethod
    def _recognizer(data, weight, kind):
        fields = {kind + suffix for suffix in ("s", "_weight", "_sha256", "_gate")}
        if not fields.intersection(data.files):
            return None
        if not fields.issubset(data.files):
            raise ValueError(f"Incomplete {kind} and continuation classifier")
        categories = data[kind + "_weight"].astype(np.float32)
        gate = data[kind + "_gate"].astype(np.float32)
        if (
            categories.shape != weight.shape
            or gate.shape != (2 * (weight.shape[0] - 1) + 1,)
            or not np.isfinite(categories).all()
            or not np.isfinite(gate).all()
        ):
            raise ValueError(f"Mismatched {kind} and continuation classifier")
        return gate, categories

    @staticmethod
    def _load_spans(data, seeds, prefix, roles, actions):
        """The frozen parent can be evaluated without the newer per-mention weights."""
        import torch

        if not any(k.startswith(prefix) for k in data.files):
            return []
        members = [span_network(int(data["shape"][-1]), len(actions)) for _ in seeds]
        keys = members[0].state_dict()
        if (
            not all(prefix + k in data.files for k in ("seeds", "roles", "actions", *keys))
            or data[prefix + "seeds"].tolist() != seeds
            or tuple(data[prefix + "roles"]) != roles
            or tuple(data[prefix + "actions"]) != actions
            or any(data[prefix + k].shape != (len(seeds), *v.shape) for k, v in keys.items())
        ):
            raise ValueError("Invalid category span checkpoint")
        weights = {k: torch.from_numpy(data[prefix + k].astype(np.float32)) for k in keys}
        for i, member in enumerate(members):
            member.load_state_dict({k: value[i] for k, value in weights.items()})
            member.eval()
        return members

    def _load(self, data, digest, prefix, outputs, seeds=None):
        """Both classifiers use the same Qwen features and ordered category facts."""
        import torch

        width, _, _, token_width = data["shape"].tolist()
        shape = (width, 8, sum(map(len, outputs.values())), token_width)
        models = [network(*shape) for _ in (seeds or [0])]
        keys = models[0].state_dict()
        name = prefix + "."
        fields = ("version", "scale", "base", "shape", *outputs, *keys)
        batch = (len(seeds),) if seeds else ()
        if seeds:
            fields += ("seeds",)
        if (
            not all(name + k in data.files for k in fields)
            or data[name + "version"].item() != VERSION
            or data[name + "scale"].item() != self.scale
            or data[name + "base"].item() != digest
            or tuple(data[name + "shape"]) != shape
            or (seeds and data[name + "seeds"].tolist() != seeds)
            or any(data[name + k].shape != batch + tuple(v.shape) for k, v in keys.items())
            or any(data[name + k].tolist() != v for k, v in outputs.items())
        ):
            raise ValueError(f"Invalid category {prefix} checkpoint")
        weights = {k: torch.from_numpy(data[name + k].astype(np.float32)) for k in keys}
        for i, model in enumerate(models):
            model.load_state_dict({k: w[i] if seeds else w for k, w in weights.items()})
            model.eval()
        return models

    @staticmethod
    def _scores(models, outputs, inputs):
        import torch

        with torch.inference_mode():
            scores = torch.stack([model(*inputs)[0] for model in models]).mean(dim=0)
            parts = scores.split(list(map(len, outputs.values())))
        return {
            name: dict(zip(labels, part.tolist(), strict=True))
            for (name, labels), part in zip(outputs.items(), parts, strict=True)
        }

    def predict(self, vectors, observations, tokens, lengths):
        import torch

        with torch.inference_mode():
            inputs = (
                torch.from_numpy(vectors) * self.scale,
                torch.from_numpy(observations),
                torch.from_numpy(tokens),
                torch.from_numpy(lengths),
            )
            # Share one Qwen pass. Average logits before any slot or grammar decisions.
            scores = torch.stack([member(*inputs) for member in self.members]).mean(dim=0)
        return {
            name: block
            for name, block in zip(
                OUTPUTS,
                np.split(
                    scores.numpy(),
                    np.cumsum([len(x) for x in self.outputs.values()])[:-1],
                    axis=1,
                ),
                strict=True,
            )
        }

    def mention_scores(self, order, message, vocabulary, offsets, prefix, tokens, lengths):
        """Add local evidence only if the resolved nouns align with the original token order."""
        members = self.spans.get(len(order))
        if not members or offsets is None:
            return None, None
        mentions = named_spans(message.strip(), vocabulary)
        if tuple(name for _, _, name in mentions) != tuple(order):
            return None, None
        locations = token_spans(mentions, offsets, prefix)
        if not locations:
            return None, None
        import torch

        with torch.inference_mode():
            spans = torch.tensor([locations])
            local = torch.stack([model(tokens, lengths, spans)[0] for model in members]).mean(0)
            nouns = None
            if self.nouns and len(order) == len(SPAN_ROLES):
                scores = torch.stack([model(tokens, lengths, spans)[0, :, 0] for model in self.nouns])
                nouns = dict(zip(SPAN_ROLES, scores.mean(0).tolist(), strict=True))
            return local, nouns

    @staticmethod
    def refine_binding(intent, scores):
        if scores is None:
            return
        import torch

        with torch.inference_mode():
            # The local context can identify a noun even when the action
            # remains ambiguous. Give equal weight to the marginal and
            # joint evidence. Scale chosen on prior development contrasts.
            scores = 2 * (scores + scores.logsumexp(dim=1, keepdim=True))
        for role, row in zip(SPAN_ROLES, scores.tolist(), strict=True):
            for action, score in zip(SPAN_ACTIONS, row, strict=True):
                intent["binding"][role + "_" + action] += score

    def resolve_pair(
        self, scores, treatment, req, order, context, vocabulary, message, offsets, prefix, tokens, lengths
    ):
        """Use two named articles in spoken order, never a candidate inferred by retrieval."""
        if (
            not self.directions
            or treatment not in {"recall", "carry_budget"}
            or req.changes.excluded_subcategories
            or req.invalid_budget
            or "budget" in req.clear
            or req.carry - {"budget"}
            or req.changes.max_price is not None
            or req.changes.min_price is not None
            or max(scores["route"], key=scores["route"].get) != "new"
            or tuple(k for _, _, k in named_spans(message.strip(), vocabulary)) != tuple(order)
        ):
            return treatment
        import torch

        inputs = (message, offsets, prefix, torch.from_numpy(tokens), torch.from_numpy(lengths))
        votes = review.request_scores(self.directions, *inputs)
        if votes is None:
            return treatment
        pair = dict(zip(review.DIRECTIONS, votes.tolist(), strict=True))
        label = max(pair, key=pair.get)
        if treatment == "recall" and label.endswith("_budget"):
            # A proposed donor must be the other named category and agree
            # with the independently predicted price source.
            other = order[1] if label == "first_budget" else order[0]
            donor = None
            if any(k == other for k, _, _ in context.topics):
                donor = "saved"
            elif req.names_active_topic(other, context.filters.subcategories):
                donor = "current"
            return review.two_names(
                scores,
                treatment,
                pair,
                REFERENCE_MARGIN,
                change=review.switch_vote(self.switches, *inputs),
                prices=ordinal.read(self.spans.get(0), *inputs),
                donor=donor,
            )
        return review.two_names(scores, treatment, pair, REFERENCE_MARGIN)

    def decode(self, vectors, context, message, vocabulary, tokens, lengths, *, offsets=None, prefix=0):
        req = Request.parse(
            message, vocabulary, context.size, context.mode, context.compared, interpret=False
        )
        instruction = None
        if self.instructions:
            import torch

            instruction = instructions.predict(
                self.instructions,
                message,
                offsets,
                prefix,
                torch.from_numpy(tokens),
                torch.from_numpy(lengths),
                len(vocabulary.topic_order(req.text, req.changes.subcategories)),
            )
        permission = None
        if self.permissions and stock_intent.relevant(req):
            import torch

            permission = stock_intent.predict(
                self.permissions,
                message,
                offsets,
                prefix,
                torch.from_numpy(tokens),
                torch.from_numpy(lengths),
            )
        relation = bound = None
        if self.clauses and (
            req.invalid_budget
            or req.changes.subcategories
            or req.changes.max_price is not None
            or req.changes.min_price is not None
            or grounding.STOCK_WORDS.search(message)
        ):
            import torch

            relation = clauses.predict(
                self.clauses, message, offsets, prefix, torch.from_numpy(tokens), torch.from_numpy(lengths)
            )
            req, bound = instructions.price(req, relation, instruction, REFERENCE_MARGIN)
        req, bound = stock_intent.resolve_amount(permission, req, bound, REFERENCE_MARGIN, instruction)
        predictions = self.predict(vectors, context.evidence(req, vocabulary)[None], tokens, lengths)
        result = {
            head: dict(zip(self.outputs[head], scores[0].tolist(), strict=True))
            for head, scores in predictions.items()
        }
        page_vote = comparison = None
        if self.displays:
            comparison = grounding.Vote(*ordinal.winner(result["comparison"]))
        if bound:
            result["bound"] = {bound: 1.0}
        # The network predicts whether the shopper gave an absolute criterion
        # or pointed to the previous decision. Resolve learned references only
        # against the information supplied to this forward (including in ablations).
        resolve_transfer(result)
        votes = None
        program = None
        if (
            context.mode == "start"
            and self.programs
            and max(result["goal"], key=result["goal"].get) == "bundle"
        ):
            import torch

            initial = review.predict_program(
                self.programs, message, offsets, prefix, torch.from_numpy(tokens), torch.from_numpy(lengths)
            )
            review.opening(result, initial, req, REFERENCE_MARGIN)
        if self.review and context.mode in {"list", "pair", "focus"}:
            import torch

            votes = review.predict(
                self.review, message, offsets, prefix, torch.from_numpy(tokens), torch.from_numpy(lengths)
            )
            program = review.predict_program(
                self.programs, message, offsets, prefix, torch.from_numpy(tokens), torch.from_numpy(lengths)
            )
            # A single-item request is also possible after a category
            # change. Score a tentative bundle against the same two votes
            # used on the first turn, without running Qwen again.
            if max(result["goal"], key=result["goal"].get) == "bundle":
                review.opening(result, program, req, REFERENCE_MARGIN)
        criterion, original = context.criterion, context.original
        treatment = max(result["treatment"], key=result["treatment"].get)
        anchor = (
            context.mode == "start" or max(result["route"], key=result["route"].get) == "new"
        ) and max(result["goal"], key=result["goal"].get) in {"list", "details"}
        reuse = treatment == "recall" or treatment.startswith("carry_")
        # A shopper can refer to a saved search and request a comparison or
        # choice on its results in one sentence. Score that reference even
        # when the general model proposes inspecting the current page.
        unnamed = not req.changes.subcategories and not req.changes.excluded_subcategories
        # On a first page the requested older search can be unavailable.
        # Detect that reference before executing an inspection on the wrong page.
        addressable = unnamed and (treatment == "recall" or bool(context.topics) or bool(context.size))
        if addressable or anchor or reuse or treatment == "redirect":
            order, valid = role_names(req, vocabulary, treatment)
            if len(order) == 2 and reuse:
                treatment = self.resolve_pair(
                    result,
                    treatment,
                    req,
                    order,
                    context,
                    vocabulary,
                    message,
                    offsets,
                    prefix,
                    tokens,
                    lengths,
                )
            facts = (
                history_evidence(context)
                if addressable
                else role_evidence(context, req, vocabulary, treatment, order=order, anchor=anchor)
            )
            if facts is not None:
                # Use the same frozen sentence and token states. No second Qwen call.
                import torch

                inputs = (
                    torch.from_numpy(vectors) * self.scale,
                    torch.from_numpy(facts[None]),
                    torch.from_numpy(tokens),
                    torch.from_numpy(lengths),
                )
                intent = self._scores(self.intent, INTENT_OUTPUTS, inputs)
                # Numbered errands are trained on new, literal lookups. A rank
                # in a returning query can instead date the original search.
                if len(order) == 1 and anchor and treatment == "literal":
                    independent = intent["independent"]
                    resolve_anchor(
                        result["goal"],
                        intent["anchor"],
                        has_reference=bool(req.refs),
                        separate_search=independent["yes"] > independent["no"],
                    )
                if addressable:
                    price_edit = not req.invalid_budget and (
                        req.changes.min_price is not None or req.changes.max_price is not None
                    )
                    address = 0
                    if not price_edit and (
                        treatment == "recall" or intent["reference"]["search"] > intent["reference"]["page"]
                    ):
                        vote = ordinal.read(
                            self.spans.get(0), message, offsets, prefix, inputs[2], inputs[3]
                        )
                        vote = review.ranked(intent, vote, votes, REFERENCE_MARGIN)
                        address = ordinal.combine(intent, vote, treatment, REFERENCE_MARGIN)
                    treatment = resolve_history(result, intent, treatment, price_edit=price_edit)
                    if address is None and treatment == "recall":
                        result["history"] = {"unknown": 0.0}
                        result["goal"] = {"list": 0.0}
                    if address and treatment == "recall":
                        history = result.get("history", {})
                        if history and max(history, key=history.get) in ordinal.RANKS[:4]:
                            result["history_ordinal"] = address
                elif len(order) == 3 or reuse:
                    local, nouns = self.mention_scores(
                        order, message, vocabulary, offsets, prefix, inputs[2], inputs[3]
                    )
                    evidence = ordinal.read(
                        self.spans.get(0), message, offsets, prefix, inputs[2], inputs[3]
                    )
                    if len(order) == 1:
                        roles = self._scores(self.roles, ROLE_OUTPUTS, inputs)
                        treatment = resolve_named_search(
                            result, treatment, roles, intent, saved=bool(facts[3])
                        )
                        if (
                            local is not None
                            and treatment.startswith("carry_")
                            and treatment != "carry_filters"
                        ):
                            source = dict(zip(SPAN_SOURCES, local[0].tolist(), strict=True))
                            treatment = resolve_owner(result, treatment, source, req, saved=bool(facts[3]))
                        ownership = None
                        change = None
                        if (
                            treatment == "carry_budget"
                            and "source" in result
                            and self.spans.get(1)
                            and not req.invalid_budget
                            and "budget" not in req.clear
                            and req.changes.max_price is None
                            and req.changes.min_price is None
                        ):
                            ownership = review.request_scores(
                                self.origins, message, offsets, prefix, inputs[2], inputs[3]
                            )
                        # Repeated mentions can make a single noun span
                        # ambiguous. The whole-request price and transition
                        # classifiers still see the same unambiguous target.
                        if evidence is not None and (local is not None or ownership is not None):
                            change = review.switch_vote(
                                self.switches, message, offsets, prefix, inputs[2], inputs[3]
                            )
                        if local is not None and change:
                            treatment = review.switch_search(
                                result,
                                treatment,
                                change,
                                evidence,
                                votes,
                                req,
                                REFERENCE_MARGIN,
                                owner=review.price_owner(ownership, REFERENCE_MARGIN),
                                saved=bool(facts[3]),
                                agreed_source=review.shared_source(
                                    roles["source"], intent["source"], REFERENCE_MARGIN
                                ),
                            )
                        treatment = ordinal.refine_transfer(
                            result, treatment, evidence, req, REFERENCE_MARGIN
                        )
                        if treatment == "carry_budget" and ownership is not None:
                            review.refine_origin(
                                result, ownership, REFERENCE_MARGIN, change=change, prices=evidence
                            )
                    else:
                        self.refine_binding(intent, local)
                        if local is not None:
                            ordinal.adjust_action(intent, evidence, REFERENCE_MARGIN)
                            review.named(intent, votes, nouns, REFERENCE_MARGIN)
                        action, targets = category_pair(intent, order, valid)
                        if treatment != "carry_filters" or supports_binding(
                            result["treatment"], action, targets, local, votes=votes, nouns=nouns
                        ):
                            ordinal.reinforce_operation(result, intent, evidence, req, REFERENCE_MARGIN)
                            resolve_operation(result, intent)
                            if (
                                action == "redirect"
                                and len(valid) == 3
                                and local is not None
                                and ordinal.uncertain_reset(
                                    intent, evidence, local.tolist(), REFERENCE_MARGIN
                                )
                            ):
                                # A reset discards the entire saved search. No
                                # executable target means ask before doing so.
                                targets = {}
                            result["target"] = targets
                            result["treatment"][action] = result["treatment"].pop(treatment)
                            treatment = action
        matched_topic = any(name in req.changes.subcategories for name, _, _ in context.topics)
        saved_cards = bool(req.refs) and matched_topic
        if (
            treatment == "literal"
            and not reuse
            and len(req.changes.subcategories) == 1
            and max(result["route"], key=result["route"].get) == "new"
            and (
                req.carry
                or PRICE_REFERENCE.search(req.raw)
                or req.changes.min_price is not None
                or req.changes.max_price is not None
                or saved_cards
            )
        ):
            import torch

            evidence = ordinal.read(
                self.spans.get(0),
                message,
                offsets,
                prefix,
                torch.from_numpy(tokens),
                torch.from_numpy(lengths),
            )
            ordinal.refine_literal(result, evidence, req, REFERENCE_MARGIN)
            if votes is not None and (req.changes.max_price is not None or saved_cards):
                change = review.switch_vote(
                    self.switches,
                    message,
                    offsets,
                    prefix,
                    torch.from_numpy(tokens),
                    torch.from_numpy(lengths),
                )
                treatment = review.switch_search(
                    result,
                    treatment,
                    change,
                    evidence,
                    votes,
                    req,
                    REFERENCE_MARGIN,
                    saved=matched_topic,
                )
        treatment = review.revisit(
            result, program, req, treatment, saved=matched_topic, margin=REFERENCE_MARGIN
        )
        from .qwen_policy import transfer_source

        own_fields = (
            "source" in result
            and len(vocabulary.topic_order(req.text, req.changes.subcategories)) == 1
            and transfer_source(result, treatment, "") == "saved"
        )
        if treatment == "recall" or own_fields:
            role = req.target_role(vocabulary, treatment, result["target"])
            target, _ = req.topic_roles(vocabulary, role, treatment)
            if not target and "history" in result:
                rank = max(result["history"], key=result["history"].get)
                position = saved_index(rank, len(context.topics))
                if position is not None:
                    target = context.topics[position][0]
            saved = {article: (first, last) for article, first, last in context.topics}
            original, criterion = saved.get(target, ("", ""))
        resolve_criterion(result["goal"], criterion, original)
        unmodified_page = (
            bool(context.size)
            and not req.clear
            and not req.carry
            and (
                req.changes == Constraints()
                or (
                    len(context.filters.subcategories) == 1
                    and req.on_page(context.filters).changes
                    == Constraints(subcategories=context.filters.subcategories)
                )
            )
        )
        if (unnamed or unmodified_page) and treatment == "literal" and not req.invalid_budget:
            use_page = unnamed
            if votes is not None and (req.refs or unmodified_page):
                import torch

                change = review.switch_vote(
                    self.switches,
                    message,
                    offsets,
                    prefix,
                    torch.from_numpy(tokens),
                    torch.from_numpy(lengths),
                    paged=context.paged,
                )
                if unmodified_page:
                    review.visible_action(result, votes, change, req.refs, REFERENCE_MARGIN)
                if req.refs and (unnamed or context.paged):
                    adjusted = review.switch_page(votes, change, REFERENCE_MARGIN, paged=context.paged)
                    use_page |= adjusted is not votes
                    votes = adjusted
            if use_page:
                review.page(
                    result, votes, compared=context.compared, refs=req.refs, margin=REFERENCE_MARGIN
                )
        elif treatment in {"recall", "redirect"}:
            review.after_search(result, votes, treatment, REFERENCE_MARGIN)
        route = max(result["route"], key=result["route"].get)
        goal = max(result["goal"], key=result["goal"].get)
        # The comparison readout sees references to previous pairs.
        # A new group of page positions has a separate scope prediction.
        on_pair = (
            route == "current"
            and len(context.compared) == 2
            and max(result["scope"], key=result["scope"].get) in {"pair", "previous", "opening"}
            and not req.refs
        )
        switching = route == "new" and treatment in {"redirect", "recall", "carry_budget"}
        if votes and (on_pair or switching) and goal in {"price", "rating"}:
            review.refine(result, votes, on_pair=on_pair, margin=REFERENCE_MARGIN)
        review.apply_program(
            result,
            program,
            req,
            same_page=unmodified_page and treatment == "literal",
            unnamed_history=unmodified_page and treatment == "recall" and "history" in result,
            paged=context.paged,
            margin=REFERENCE_MARGIN,
        )
        if self.purpose is not None and not req.changes.subcategories:
            names, weight = self.purpose
            pooled = grounding.mean_features(vectors)[0]
            purpose = pooled @ weight[:-1] + weight[-1]
            result["purpose"] = dict(zip(names, purpose.tolist(), strict=True))
            if self.descriptions is not None:
                gate, categories = self.descriptions
                logit = float(vectors[0] @ gate[:-1] + gate[-1])
                prediction = pooled @ categories[:-1] + categories[-1]
                joint = dict(zip(names, prediction.tolist(), strict=True))
                if self.attributes is not None:
                    # Each training set contains both new items and continuations.
                    # Preserve the broad gate's lead on earlier page commands.
                    specialized, attributes = self.attributes
                    other = float(vectors[0] @ specialized[:-1] + specialized[-1])
                    result["attribute_request"] = other > 0
                    logit = (2 * logit + other) / 3
                    values = pooled @ attributes[:-1] + attributes[-1]
                    joint = grounding.corroborate_description(
                        result, joint, dict(zip(names, values.tolist(), strict=True))
                    )
                result["new_product"] = float(np.exp(-np.logaddexp(0.0, -logit)))
                result["described_article"] = joint
                if self.category is not None:
                    labels = pooled @ self.category[:-1] + self.category[-1]
                    result["conditional_article"] = dict(zip(names, labels.tolist(), strict=True))
        reading = order = ownership_vote = condition_vote = None
        # Preserve the original contextual scores before the address and
        # condition heads cast votes for their own operations.
        contextual_target = result.get("target", {}).copy() if permission else None
        if self.displays:
            page_vote = grounding.Vote(*ordinal.winner(result["route"]))
        if self.groundings:
            import torch

            inputs = (message, offsets, prefix, torch.from_numpy(tokens), torch.from_numpy(lengths))
            prior_page = ordinal.winner(result["route"])
            prior_action = ordinal.winner(result["treatment"])
            reading = grounding.read(self.groundings, *inputs)
            if reading:
                grounding.combine(result, reading, context, req, vocabulary, margin=REFERENCE_MARGIN)
            if self.conditions and (
                req.changes.subcategories
                or req.changes.min_price is not None
                or req.changes.max_price is not None
            ):
                names = vocabulary.topic_order(req.text, req.changes.subcategories)
                source = conditions.predict(self.conditions, *inputs, mentions=len(names))
                condition_vote = source[1] if source else None
                source = clauses.combine(source, relation, req, names, REFERENCE_MARGIN, reading)
                ownership_vote = source[0] if source else None
                conditions.reconcile(result, source, req, context, names, REFERENCE_MARGIN, reading)
                clauses.apply(result, relation, req, context, names, REFERENCE_MARGIN, source)
                if not names and context.size:
                    grounding.priced_description(result, relation, reading, REFERENCE_MARGIN)
            if self.spans.get(2) and (names := grounding.transfer_candidates(result, req, vocabulary)):
                local, _ = self.mention_scores(
                    names,
                    message,
                    vocabulary,
                    offsets,
                    prefix,
                    inputs[-2],
                    inputs[-1],
                )
                grounding.rank_recipient(result, local, REFERENCE_MARGIN)
            if self.timing and (context.size or context.topics):
                when = temporal.predict(self.timing, *inputs)
                order = temporal.read_order(self.orders, *inputs) if self.orders else None
                temporal.apply(
                    result,
                    when,
                    context,
                    req,
                    vocabulary,
                    reading,
                    REFERENCE_MARGIN,
                    prior_page,
                    order,
                    prior_action,
                )
        instructions.apply(
            result,
            instruction,
            req,
            context,
            vocabulary,
            REFERENCE_MARGIN,
            reading=reading,
            relation=relation,
            owner=ownership_vote,
            order=order,
        )
        if permission and req.changes.subcategories:
            names = vocabulary.topic_order(req.text, req.changes.subcategories)
            stock_intent.resolve_owner(
                result,
                req,
                context,
                permission,
                names,
                REFERENCE_MARGIN,
                contextual=contextual_target,
                owner=ownership_vote,
                order=order,
                relation=relation,
                instruction=instruction,
            )
        if permission:
            alternatives = [v.stock for v in (instruction, reading, relation) if v]
            if condition_vote:
                alternatives.append(condition_vote)
            stock_intent.apply(
                result, req, context, permission, REFERENCE_MARGIN, alternatives=alternatives
            )
        if self.displays and card_scope.eligible(context, req):
            import torch

            choice = card_scope.predict(
                self.displays, message, offsets, prefix, torch.from_numpy(tokens), torch.from_numpy(lengths)
            )
            card_scope.apply(
                result,
                req,
                context,
                choice,
                REFERENCE_MARGIN,
                reading=reading,
                instruction=instruction,
                order=order,
                comparison=comparison,
                page_vote=page_vote,
            )
        return result


def history_evidence(context):
    """Predict the requested distance independently of retention capacity."""
    # Padding keeps the shared role input width. A request for the third
    # search still means third with only two saved. Validate availability
    # after decoding, so dropping a slot cannot renumber the request.
    return np.asarray(
        [False] * 4
        + [bool(context.size), bool(context.compared), context.focus is not None, context.waiting],
        dtype=np.float32,
    )


def resolve_history(result, intent, treatment, *, price_edit=False):
    """Let the model separate page references from a ranked request for a saved search."""
    history = intent["history"]
    rank = max(history, key=history.get)
    reference = intent["reference"]
    if rank == "page" or reference["page"] >= reference["search"]:
        if treatment == "recall":
            # Neither guess a category nor silently take the latest search
            # when the two learned decisions disagree about an unnamed return.
            result["history"] = {"unknown": 0}
        return treatment
    routes, actions = result["route"], result["treatment"]
    route = max(routes, key=routes.get)
    # The specialist has to overcome the contrary evidence from both
    # the general route and action predictions before changing a page action.
    margin = (history[rank] - history["page"] + reference["search"] - reference["page"]) / 2
    disagreement = (routes[route] - routes["new"] + actions[treatment] - actions["recall"]) / 2
    if rank == "unknown" and price_edit and route == "edit" and treatment == "literal":
        # The history head can identify a possible return without identifying
        # a slot. Require a clear advantage over an executable model-proposed
        # price edit. Specific saved ranks still compete on their usual score.
        # Cap that extra weight at the weaker of the two model votes. A
        # tentative edit must not suppress an otherwise strong clarification.
        disagreement += min(
            REFERENCE_MARGIN, routes["edit"] - routes["new"], actions["literal"] - actions["recall"]
        )
    if treatment != "recall" and margin <= disagreement:
        return treatment
    result["history"] = history
    routes["new"], routes[route] = routes[route], routes["new"]
    actions["recall"], actions[treatment] = actions[treatment], actions["recall"]
    if rank == "unknown":
        result["goal"] = {"list": 0}
    else:
        resolve_operation(result, intent, ranked=True)
    return "recall"


def resolve_anchor(goals, estimates, *, has_reference, separate_search=False):
    """Disambiguate the two page actions with the learned ordinal role."""
    primary = max(goals, key=goals.get)
    if primary not in {"list", "details"}:
        return
    choice = max(estimates, key=estimates.get)
    selected = {"task": "list", "card": "details"}.get(choice, primary)
    if not has_reference:
        # An independent lookup has no page-local focus to inherit. Without
        # a card reference, the ordinal head cannot add an inspection.
        if separate_search:
            selected = "list"
        elif choice == "card":
            return
    if primary != selected:
        goals[selected], goals[primary] = goals[primary], goals[selected]


def resolve_operation(result, intent, *, ranked=False):
    """Combine the general and context-specific predictions within the chosen search."""
    goals = result["goal"]
    primary = max(goals, key=goals.get)
    if not ranked and primary not in intent["operation"]:
        return
    # Reorder only compatible goals. Do not change the search route score.
    prior = 0.5 if ranked else 1.0
    scores = {k: prior * goals[k] + v for k, v in intent["operation"].items()}
    chosen = max(scores, key=scores.get)
    goals[chosen], goals[primary] = goals[primary], goals[chosen]
    if chosen in {"price", "rating"}:
        # The operation examples include many simple choices. Give the
        # general model more weight on optional steps so these examples
        # do not routinely suppress a separately requested comparison.
        for general, specific in (("comparison", "compare_next"), ("description", "open_next")):
            for k, v in intent[specific].items():
                result[general][k] += 0.5 * v


def supports_binding(treatments, action, targets, local, *, votes=None, nouns=None):
    """Can a grounded action replace an ambiguous three-name transfer?

    Compare the cost of overriding the general proposal with a separate
    vote for the same action and object. Only consider a complete triple
    with aligned mentions. The executor otherwise asks for a category.
    """
    if local is None:
        return False
    choices = sorted(
        (score, role, option)
        for role, row in zip(SPAN_ROLES, local.tolist(), strict=True)
        for option, score in zip(SPAN_ACTIONS, row, strict=True)
    )
    score, role, option = choices[-1]
    cost = treatments["carry_filters"] - treatments[action]
    selected = max(targets, key=targets.get)
    if option == action and role == selected and score - choices[-2][0] > cost:
        return True
    # An explicitly requested transfer never enters this path. Require
    # independent, high-margin agreement before resolving an ambiguous one.
    if not votes or not nouns or nouns.keys() != targets.keys():
        return False
    operation, gap = ordinal.winner(votes.location)
    noun, lead = ordinal.winner(nouns)
    strength = min(gap, lead)
    return operation == action and noun == selected and strength >= 2 * REFERENCE_MARGIN and strength > cost


def category_pair(intent, order, valid):
    """Decode one admissible target/action pair from the same transformer pass."""
    candidates = {}
    for action in ("recall", "redirect"):
        # The six-way estimate preserves the link between the verb and its
        # object. The other predictions can share examples across positions.
        logits = {
            key: value + intent["binding"][key + "_" + action] + intent["action"][action]
            for key, value in intent["target"].items()
        }
        candidates[action] = project_target(logits, order, valid)
    selected = max(candidates, key=lambda a: max(candidates[a].values()))
    return selected, candidates[selected]


def resolve_named_search(scores, primary, roles, intent, *, saved):
    """Decide what to reuse, retaining the joint score of the search action."""
    if saved:
        # The live page and an earlier search compete for the same field.
        # The contrastive model has extra supervision for the owner of
        # individual fields, including price edits after a switch.
        source = {key: (value + 2 * intent["source"][key]) / 3 for key, value in roles["source"].items()}
        roles = {**roles, "source": source}
        donor = max(source, key=source.get)
        if donor != "recall":
            # The same name can identify a previously visited target while
            # the filters come from the active page. Decide the subset only
            # after choosing the donor, with either donor allowed.
            extent = intent["extent"]
            if donor == "current" and extent["all"] > extent["fields"]:
                transfer = "carry_filters"
            else:
                transfer = selected_fields(dict(intent))
            scores["source"] = source
            scores["treatment"][transfer] = scores["treatment"].pop(primary)
            return transfer
    treatment = resolve_source(scores, primary, roles)
    # An earlier errand can be mentioned while opening an unrelated search.
    # A genuine recall still requires a valid saved topic at execution time.
    independent = intent["independent"]
    if treatment == "recall" and independent["yes"] > independent["no"]:
        scores["treatment"]["redirect"] = scores["treatment"].pop(treatment)
        scores.pop("source")
        return "redirect"
    return treatment


def resolve_owner(scores, treatment, local, req, *, saved):
    """Resolve a named field transfer or a model-predicted independent price."""
    if (
        treatment == "carry_budget"
        and not req.carry
        and not req.invalid_budget
        and (req.changes.max_price is not None or req.changes.min_price is not None)
        and local["literal"] - max(local[k] for k in ("current", "saved", "recall")) >= REFERENCE_MARGIN
    ):
        # The shopper provided the new price. No inferred number or
        # missing price can authorize dropping a previous constraint.
        scores["treatment"]["literal"] = scores["treatment"].pop(treatment)
        scores.pop("source")
        return "literal"
    if saved:
        # The local head also learns from paired changes to the source
        # phrase. Weight it twice, as calibrated on earlier transfer
        # requests, while retaining the existing abstention threshold.
        for key in ("current", "saved"):
            scores["source"][key] = (scores["source"][key] + 2 * local[key]) / 3
    return treatment


def resolve_source(scores, primary, roles):
    """Refine a single-category transfer or recall while preserving its joint score."""
    # Reopening the whole saved search and bringing back only some of
    # its fields share a donor but must produce different plans.
    choices = scores["treatment"]
    source = max(roles["source"], key=roles["source"].get)
    if source == "recall":
        treatment = "recall"
    elif source == "saved":
        treatment = selected_fields(roles)
    else:
        treatment = max((k for k in choices if k.startswith("carry_")), key=choices.get)
    scores["source"] = roles["source"]
    if treatment != primary:
        choices[treatment] = choices.pop(primary)
    return treatment


def resolve_transfer(scores):
    """Decode a nonempty subset only for an explicitly enumerated transfer.

    The independent binary heads share training signal between short and
    long enumerations. 'All my filters' has a separate score, since it can
    copy a partial search without requiring every slot to be present.
    """
    treatment = scores["treatment"]
    if "carry_named" not in treatment:
        return
    treatment[selected_fields(scores)] = treatment.pop("carry_named")


def selected_fields(scores):
    margin = {}
    for slot in TRANSFER_SLOTS:
        logits = scores.pop("keep_" + slot)
        margin[slot] = logits["yes"] - logits["no"]
    # Maximum likelihood under the schema constraint of at least one slot.
    keep = [slot for slot, score in margin.items() if score > 0] or [max(margin, key=margin.get)]
    return "carry_" + "_".join(keep)


def resolve_criterion(scores, criterion, original=""):
    """Retain the best scoring expression for each executable criterion."""
    other = {"price": "rating", "rating": "price"}
    for reference, target in (
        ("reuse", criterion),
        ("switch", other.get(criterion)),
        ("original", original or criterion),
    ):
        if reference in scores:
            key = target or "unsure"
            scores[key] = max(scores[key], scores.pop(reference))
