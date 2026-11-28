"""SFT conversations: public task + candidate code prompt, JSON label target in assistant."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Sequence

from hallucode.domain.candidates import CORRECT, FUNCTIONAL, RUNTIME, SYNTAX, normalise_labels

PUBLIC_RULES = """You are an experienced code analyst identifying code hallucinations.

Levels (sequential: a lower level excludes a higher one):
- syntax: Python syntax error, such as incorrect or incomplete code.
- runtime: compiles but fails when executed, such as an invalid call or undefined variable.
- functional: executable but deviates from what the task requested.
- correct: well-formed with no functional error.

Return JSON with a non-empty "levels" list; each item has "level" and a general
"explanation" (no specific test cases or inputs). When the code is correct,
return exactly one entry with level "correct"."""


def candidate_code(record: dict) -> str:
    for name in ("response", "delivered_code", "code", "generated_code"):
        value = record.get(name)
        if isinstance(value, str) and value.strip():
            return value
    raise ValueError(f"record {record.get('candidate_id')!r} has no candidate code")


def _levels(record: dict) -> list[dict[str, str]]:
    levels: list[dict[str, str]] = []
    for entry in record.get("explanations") or ():
        if isinstance(entry, dict):
            level = entry.get("level") or entry.get("level_name")
            levels.append({"level": str(level), "explanation": str(entry.get("explanation", ""))})
        else:
            levels.append({"level": str(getattr(entry, "level", "")),
                           "explanation": str(getattr(entry, "explanation", ""))})
    return levels


def target_text(record: dict) -> str:
    """The supervised assistant answer (never part of the prompt)."""
    literal = record.get("target")
    if isinstance(literal, str) and literal.strip():
        return literal
    levels = _levels(record)
    if not levels:
        raise ValueError(f"record {record.get('candidate_id')!r} has no target or explanations")
    return json.dumps({"levels": levels}, ensure_ascii=False)


def target_labels(example: dict) -> tuple[str, ...]:
    """Class names supervised by the target, in a deterministic order."""
    payload = example.get("target_payload", example.get("target", ""))
    names: set[str] = set()
    try:
        parsed = json.loads(payload) if isinstance(payload, str) else payload
    except json.JSONDecodeError:
        parsed = None
    for entry in (parsed or {}).get("levels") or () if isinstance(parsed, dict) else ():
        level = entry.get("level") if isinstance(entry, dict) else None
        if level:
            names.add(str(level))
    if not names:
        names.update(example.get("labels") or ())
    return tuple(sorted(normalise_labels(names)))


def build_example(record: dict, *, prompt_builder: Callable[[dict], Sequence[dict]] | None = None) -> dict:
    """Build one SFT example; the target is only ever the assistant message."""
    if prompt_builder is not None:
        messages: Sequence[dict] = [dict(message) for message in prompt_builder(record)]
    else:
        prompt = str(record.get("prompt") or record.get("problem_description") or "")
        entry_point = record.get("entry_point") or "(not provided)"
        mode = record.get("completion_mode") or record.get("mode") or "body"
        system = (
            f"{PUBLIC_RULES}\n\n# Problem Description\n{prompt}\n\n"
            f"# Entry Point\n{entry_point}\n# Completion Mode\n{mode}"
        )
        messages = (
            {"role": "system", "content": system},
            {"role": "user", "content": candidate_code(record)},
        )
    if any(message.get("role") not in {"system", "user"} for message in messages):
        raise ValueError("prompt messages must be system/user only")
    target = target_text(record)
    example = {
        "task_id": record.get("task_id", ""),
        "candidate_id": record.get("candidate_id", ""),
        "split": record.get("split", ""),
        "messages": [dict(message) for message in messages],
        "target": target,
        "target_payload": target,
        "labels": sorted(normalise_labels(record.get("reference_labels") or record.get("labels") or ())),
    }
    if target.strip() and any(target.strip() in (m.get("content") or "") for m in example["messages"]):
        raise ValueError("supervised target leaked into the prompt messages")
    return example


def render_conversation(messages: Iterable[dict], tokenizer=None, *, add_generation_prompt: bool = False) -> str:
    """Render with the same function inference uses, so train and predict agree.

    ``providers.hf_text.render_conversation`` is the single renderer: the
    checkpoint's chat template when it has one, otherwise a deterministic
    transcript ending in the shared response marker.
    """
    from hallucode.providers.hf_text import RESPONSE_MARKER
    from hallucode.providers.hf_text import render_conversation as shared

    text = shared(tokenizer, [dict(message) for message in messages])
    if not add_generation_prompt and text.endswith(RESPONSE_MARKER):
        return text[: -len(RESPONSE_MARKER)]
    return text


def render_prompt(example: dict, tokenizer=None) -> str:
    """Inference prompt for the same conversation (no target)."""
    return render_conversation(example["messages"], tokenizer, add_generation_prompt=True)


def to_text(example: dict, tokenizer=None) -> str:
    """Full deterministic training text: rendered prompt followed by the supervised target."""
    return render_prompt(example, tokenizer) + example["target"]


def _encode(tokenizer, text: str) -> list[int]:
    return [int(token) for token in tokenizer.encode(text, add_special_tokens=False)]


def encode_example(example: dict, tokenizer, *, max_seq_length: int | None = None) -> dict:
    """Tokenize one example and mask every prompt token with ``-100``."""
    prompt_text = render_prompt(example, tokenizer)
    input_ids = _encode(tokenizer, prompt_text + example["target"])
    prompt_ids = _encode(tokenizer, prompt_text)
    if input_ids[: len(prompt_ids)] != prompt_ids:
        raise ValueError("tokenized prompt is not a prefix of the full sequence")
    labels = [-100] * len(prompt_ids) + input_ids[len(prompt_ids):]
    if max_seq_length is not None and len(input_ids) > max_seq_length:
        input_ids, labels = input_ids[:max_seq_length], labels[:max_seq_length]
        if not any(label != -100 for label in labels):
            raise ValueError("max_seq_length truncates the sequence before the supervised target")
    if not any(label != -100 for label in labels):
        raise ValueError("example has no supervised tokens after prompt masking")
    return {"input_ids": input_ids, "labels": labels, "attention_mask": [1] * len(input_ids)}


def balance_train_records(records: Sequence[dict], balance) -> list[dict]:
    """Downsample train rows to the configured runtime:functional:correct ratio."""
    if not balance.enabled:
        return list(records)
    buckets: dict[str, list[dict]] = {RUNTIME: [], FUNCTIONAL: [], CORRECT: []}
    for record in records:
        labels = normalise_labels(record.get("reference_labels") or record.get("labels") or ())
        if balance.exclude_syntax and SYNTAX in labels:
            continue
        primary = RUNTIME if RUNTIME in labels else FUNCTIONAL if FUNCTIONAL in labels else CORRECT
        buckets[primary].append(record)
    wanted = {name: ratio for name, ratio in zip((RUNTIME, FUNCTIONAL, CORRECT), balance.ratios) if ratio > 0}
    if not wanted:
        return []
    largest = max(wanted.values())
    limits = {
        name: min(len(buckets[name]), max(0, int(len(buckets[name]) * ratio / largest)))
        for name, ratio in wanted.items()
    }
    keep = {id(record) for name, limit in limits.items() for record in buckets[name][:limit]}
    return [record for record in records if id(record) in keep]
