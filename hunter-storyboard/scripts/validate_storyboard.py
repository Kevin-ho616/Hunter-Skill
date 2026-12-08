#!/usr/bin/env python3
"""
Hunter Storyboard Validator (Zero-Dependency Python 3 Stdlib CLI)

Validates second-by-second AI video storyboard prompts for:
1. Required structural headers (【全局设定】 and 【逐秒分镜脚本】)
2. Timeline continuity (exact 0s start, zero gaps/overlaps, exact target duration end)
3. Declared vs. actual shot count consistency and golden shot-density bounds
4. Dual-mode @tag integrity:
   - mode=t2v: strictly forbids any @tag references
   - mode=ref: requires @tag usage and cross-checks against Layer 1 declarations
5. Spoken dialogue pacing budget (<= 4.5 CN chars/s, <= 3.0 EN words/s, no speech in <1.5s shots)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Set, Tuple

# Regex patterns
FENCE_RE = re.compile(r"```[a-zA-Z0-9_-]*\n(.*?)```", re.DOTALL)
GLOBAL_HEADER_RE = re.compile(r"【\s*全局设定\s*】")
SCRIPT_HEADER_RE = re.compile(
    r"【\s*逐秒分镜脚本(?:\s*[（(]\s*(\d+(?:\.\d+)?)s?\s*[-–—~]\s*(\d+(?:\.\d+)?)s\s*[，,]\s*共\s*(\d+)\s*镜\s*[）)])?\s*】"
)
SHOT_RE = re.compile(r"\[(\d+(?:\.\d+)?)s?\s*[-–—~]\s*(\d+(?:\.\d+)?)s\]")
TAG_RE = re.compile(r"(?<![A-Za-z0-9_.\-])@([A-Za-z0-9_\-\u4e00-\u9fff]+)")

# Spoken dialogue patterns (deliberately excludes SFX/on-screen text quotes)
DIALOGUE_RE = re.compile(
    r"(?:台词|旁白|画外音|配音|独白|对白|高喊|齐声高喊|轻声道|轻声说|低声说|说道|开口道|喊道|VO|Voiceover|Dialogue)"
    r"(?:\s*[（(][^）)]{0,45}[）)])?"
    r"\s*[：:]\s*"
    r"(?:“([^”]+)”|\"([^\"]+)\"|「([^」]+)」)",
    re.IGNORECASE,
)

CN_CHAR_RE = re.compile(r"[\u4e00-\u9fff0-9]")
EN_WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
EPS = 1e-6


@dataclass
class ShotInfo:
    index: int
    start: float
    end: float
    duration: float
    cn_chars: int = 0
    en_words: int = 0
    dialogues: List[str] = field(default_factory=list)


@dataclass
class ValidationResult:
    label: str
    mode: str
    target_duration: Optional[float]
    actual_duration: Optional[float]
    shot_count: int
    declared_shot_count: Optional[int]
    avg_shot_duration: Optional[float]
    used_tags: List[str]
    declared_tags: List[str]
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    shots: List[ShotInfo] = field(default_factory=list)

    def ok(self, strict: bool = False) -> bool:
        if self.errors:
            return False
        if strict and self.warnings:
            return False
        return True

    def to_dict(self, strict: bool = False) -> dict:
        return {
            "label": self.label,
            "ok": self.ok(strict=strict),
            "mode": self.mode,
            "target_duration": self.target_duration,
            "actual_duration": self.actual_duration,
            "shot_count": self.shot_count,
            "declared_shot_count": self.declared_shot_count,
            "avg_shot_duration": round(self.avg_shot_duration, 2)
            if self.avg_shot_duration is not None
            else None,
            "used_tags": self.used_tags,
            "declared_tags": self.declared_tags,
            "errors": self.errors,
            "warnings": self.warnings,
        }


def extract_tags(text: str) -> Set[str]:
    return {m.group(1) for m in TAG_RE.finditer(text)}


def extract_storyboard_units(raw_text: str) -> List[Tuple[str, str, str]]:
    """
    Returns a list of (label, declaration_context, prompt_body).
    Handles both multi-example Markdown docs with fenced code blocks and raw text prompts.
    """
    fence_matches = list(FENCE_RE.finditer(raw_text))
    storyboard_fences = [
        m
        for m in fence_matches
        if SCRIPT_HEADER_RE.search(m.group(1))
        or GLOBAL_HEADER_RE.search(m.group(1))
        or SHOT_RE.search(m.group(1))
    ]

    if not storyboard_fences:
        # Treat entire file as a single raw prompt
        gm = GLOBAL_HEADER_RE.search(raw_text)
        sm = SCRIPT_HEADER_RE.search(raw_text)
        split_idx = None
        if gm and sm:
            split_idx = min(gm.start(), sm.start())
        elif gm:
            split_idx = gm.start()
        elif sm:
            split_idx = sm.start()

        if split_idx is not None:
            decl_ctx = raw_text[:split_idx]
            body = raw_text[split_idx:]
        else:
            decl_ctx = ""
            body = raw_text

        # Trim trailing Layer 4 review section if present outside fences
        review_split = re.search(r"\n#{1,4}\s*成片质检盯屏点|\n成片质检盯屏点", body)
        if review_split:
            body = body[: review_split.start()]
        return [("storyboard", decl_ctx, body)]

    units: List[Tuple[str, str, str]] = []
    prev_end = 0
    for idx, match in enumerate(storyboard_fences, start=1):
        prefix = raw_text[prev_end : match.start()]
        # Narrow declaration context to the nearest level-2 heading (## ...) if present
        h2_matches = list(re.finditer(r"(?m)^##\s+(.+)$", prefix))
        if h2_matches:
            last_h2 = h2_matches[-1]
            label = f"Example {idx}: {last_h2.group(1).strip()}"
            decl_ctx = prefix[last_h2.start() :]
        else:
            label = f"Block {idx}"
            decl_ctx = prefix
        units.append((label, decl_ctx, match.group(1)))
        prev_end = match.end()

    return units


def infer_mode(
    requested_mode: str, label: str, decl_ctx: str, prompt_body: str
) -> str:
    if requested_mode in ("ref", "t2v"):
        return requested_mode
    combined_meta = f"{label}\n{decl_ctx}"
    if re.search(r"Mode\s*B|纯文生|零参考|--mode\s+t2v", combined_meta, re.IGNORECASE):
        return "t2v"
    if re.search(r"Mode\s*A|参考素材筹备清单|--mode\s+ref", combined_meta, re.IGNORECASE):
        return "ref"
    if extract_tags(prompt_body) or extract_tags(decl_ctx):
        return "ref"
    return "t2v"


def format_sec(val: float) -> str:
    if abs(val - round(val)) < EPS:
        return f"{int(round(val))}s"
    return f"{val:.1f}s"


def validate_unit(
    label: str,
    decl_ctx: str,
    prompt_body: str,
    duration_override: Optional[float],
    mode_arg: str,
) -> ValidationResult:
    mode = infer_mode(mode_arg, label, decl_ctx, prompt_body)
    errors: List[str] = []
    warnings: List[str] = []

    has_global = bool(GLOBAL_HEADER_RE.search(prompt_body))
    if not has_global:
        errors.append("Missing required header `【全局设定】`.")

    script_match = SCRIPT_HEADER_RE.search(prompt_body)
    header_start: Optional[float] = None
    header_end: Optional[float] = None
    declared_shot_count: Optional[int] = None

    if not script_match:
        errors.append("Missing required header `【逐秒分镜脚本】`.")
        script_body = prompt_body
    else:
        if script_match.group(1) is not None:
            header_start = float(script_match.group(1))
            header_end = float(script_match.group(2))
            declared_shot_count = int(script_match.group(3))
        script_body = prompt_body[script_match.end() :]

    target_duration = duration_override if duration_override is not None else header_end

    if (
        duration_override is not None
        and header_end is not None
        and abs(header_end - duration_override) > EPS
    ):
        errors.append(
            f"Script header end time ({format_sec(header_end)}) does not match --duration ({format_sec(duration_override)})."
        )

    if header_start is not None and abs(header_start - 0.0) > EPS:
        errors.append(
            f"Script header start time ({format_sec(header_start)}) must begin at 0s."
        )

    # Parse shots
    shot_matches = list(SHOT_RE.finditer(script_body))
    shots: List[ShotInfo] = []

    if not shot_matches:
        errors.append("No timestamped shots found (expected format like `[00s-03s]`).")
    else:
        for i, m in enumerate(shot_matches):
            start = float(m.group(1))
            end = float(m.group(2))
            dur = end - start
            next_pos = (
                shot_matches[i + 1].start()
                if i + 1 < len(shot_matches)
                else len(script_body)
            )
            shot_text = script_body[m.end() : next_pos].strip()

            info = ShotInfo(index=i + 1, start=start, end=end, duration=dur)
            shots.append(info)

            if dur <= EPS:
                errors.append(
                    f"Shot #{i + 1} [{format_sec(start)}-{format_sec(end)}] has non-positive duration."
                )
                continue

            if i == 0 and abs(start - 0.0) > EPS:
                errors.append(
                    f"Timeline must start at 0s, but Shot #1 starts at {format_sec(start)}."
                )

            if i > 0:
                prev_end = shots[i - 1].end
                if start > prev_end + EPS:
                    errors.append(
                        f"Timeline gap between Shot #{i} (ends {format_sec(prev_end)}) and Shot #{i + 1} (starts {format_sec(start)})."
                    )
                elif start < prev_end - EPS:
                    errors.append(
                        f"Timeline overlap between Shot #{i} (ends {format_sec(prev_end)}) and Shot #{i + 1} (starts {format_sec(start)})."
                    )

            # Shot duration guardrails
            if dur < 1.0 - EPS:
                warnings.append(
                    f"Shot #{i + 1} [{format_sec(start)}-{format_sec(end)}] duration ({dur:.1f}s) is below 1.0s."
                )
            elif dur > 5.0 + EPS:
                warnings.append(
                    f"Shot #{i + 1} [{format_sec(start)}-{format_sec(end)}] duration ({dur:.1f}s) exceeds 5.0s (risk of visual drift)."
                )

            # Spoken dialogue extraction & pacing budget
            for dm in DIALOGUE_RE.finditer(shot_text):
                spoken = dm.group(1) or dm.group(2) or dm.group(3) or ""
                if spoken:
                    info.dialogues.append(spoken)
                    info.cn_chars += len(CN_CHAR_RE.findall(spoken))
                    info.en_words += len(EN_WORD_RE.findall(spoken))

            if info.dialogues:
                if dur < 1.5 - EPS:
                    warnings.append(
                        f"Shot #{i + 1} [{format_sec(start)}-{format_sec(end)}] puts spoken dialogue inside a <1.5s shot."
                    )
                cn_rate = info.cn_chars / dur
                en_rate = info.en_words / dur
                combined_load = (info.cn_chars / 4.5) + (info.en_words / 3.0)
                if info.cn_chars > 0 and info.en_words == 0 and cn_rate > 4.5 + EPS:
                    warnings.append(
                        f"Shot #{i + 1} [{format_sec(start)}-{format_sec(end)}] Chinese dialogue pace is {cn_rate:.2f} chars/s ({info.cn_chars} chars in {format_sec(dur)}), exceeding 4.5 chars/s budget."
                    )
                elif info.en_words > 0 and info.cn_chars == 0 and en_rate > 3.0 + EPS:
                    warnings.append(
                        f"Shot #{i + 1} [{format_sec(start)}-{format_sec(end)}] English dialogue pace is {en_rate:.2f} words/s ({info.en_words} words in {format_sec(dur)}), exceeding 3.0 words/s budget."
                    )
                elif info.cn_chars > 0 and info.en_words > 0 and combined_load > dur + EPS:
                    warnings.append(
                        f"Shot #{i + 1} [{format_sec(start)}-{format_sec(end)}] mixed CN/EN dialogue ({info.cn_chars} CN chars + {info.en_words} EN words in {format_sec(dur)}) exceeds speech pacing budget."
                    )

        actual_duration = shots[-1].end
        if target_duration is not None and abs(actual_duration - target_duration) > EPS:
            errors.append(
                f"Timeline ends at {format_sec(actual_duration)}, expected {format_sec(target_duration)}."
            )

        if declared_shot_count is not None and declared_shot_count != len(shots):
            errors.append(
                f"Header declares {declared_shot_count} shots, but parsed {len(shots)} shots."
            )

        avg_dur = actual_duration / len(shots) if shots else None
        if avg_dur is not None and (avg_dur < 1.8 or avg_dur > 3.8):
            warnings.append(
                f"Average shot duration ({avg_dur:.2f}s/shot) is outside recommended 1.8s–3.8s density (golden range: 2.5s–3.0s/shot)."
            )
    if not shots:
        actual_duration = None
        avg_dur = None

    # @tag validation
    used_tags = sorted(extract_tags(prompt_body))
    declared_tags = sorted(extract_tags(decl_ctx))

    if mode == "t2v":
        if used_tags:
            errors.append(
                f"Mode `t2v` forbids `@tag` references, but found: {', '.join('@' + t for t in used_tags)}."
            )
    elif mode == "ref":
        if not used_tags:
            errors.append(
                "Mode `ref` requires at least one `@tag` reference anchor in the storyboard prompt, but found none."
            )
        if declared_tags:
            undeclared = sorted(set(used_tags) - set(declared_tags))
            unused = sorted(set(declared_tags) - set(used_tags))
            if undeclared:
                errors.append(
                    f"Orphan `@tag` used in prompt without Layer 1 declaration: {', '.join('@' + t for t in undeclared)}."
                )
            if unused:
                warnings.append(
                    f"Declared Layer 1 `@tag` never referenced in prompt: {', '.join('@' + t for t in unused)}."
                )
        else:
            warnings.append(
                "No Layer 1 `@tag` asset declaration list found above prompt body; skipped declared-vs-used cross-check."
            )

    return ValidationResult(
        label=label,
        mode=mode,
        target_duration=target_duration,
        actual_duration=actual_duration,
        shot_count=len(shots),
        declared_shot_count=declared_shot_count,
        avg_shot_duration=avg_dur,
        used_tags=used_tags,
        declared_tags=declared_tags,
        errors=errors,
        warnings=warnings,
        shots=shots,
    )


def print_human_report(results: List[ValidationResult], strict: bool) -> None:
    for res in results:
        status = "PASS" if res.ok(strict=strict) else "FAIL"
        dur_str = format_sec(res.actual_duration) if res.actual_duration is not None else "N/A"
        avg_str = f"{res.avg_shot_duration:.2f}s/shot" if res.avg_shot_duration is not None else "N/A"
        print(f"[{status}] {res.label}")
        print(
            f"  Mode: {res.mode} | Duration: {dur_str} | Shots: {res.shot_count} ({avg_str})"
        )
        if res.mode == "ref":
            print(
                f"  @Tags: {len(res.used_tags)} used / {len(res.declared_tags)} declared"
            )
        for err in res.errors:
            print(f"  ERROR: {err}")
        for warn in res.warnings:
            prefix = "ERROR (strict)" if strict else "WARN"
            print(f"  {prefix}: {warn}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate high-density second-by-second AI video storyboard prompts."
    )
    parser.add_argument(
        "input",
        help="Path to storyboard text/markdown file, or '-' to read from stdin.",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=None,
        help="Expected total video duration in seconds (e.g. 15, 30, 45, 60).",
    )
    parser.add_argument(
        "--mode",
        choices=["auto", "ref", "t2v"],
        default="auto",
        help="Validation mode: `ref` (Mode A with @tags), `t2v` (Mode B zero-@tags), or `auto`.",
    )
    parser.add_argument(
        "--example-index",
        type=int,
        default=None,
        help="1-based index of a specific storyboard code block in a multi-example Markdown file.",
    )
    parser.add_argument(
        "--all-blocks",
        action="store_true",
        help="Validate every storyboard fenced code block in a Markdown file.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as errors (non-zero exit code).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Output machine-readable JSON report.",
    )

    args = parser.parse_args()

    if args.input == "-":
        raw_text = sys.stdin.read()
    else:
        path = Path(args.input)
        if not path.is_file():
            print(f"ERROR: File not found: {path}", file=sys.stderr)
            return 2
        raw_text = path.read_text(encoding="utf-8")

    units = extract_storyboard_units(raw_text)
    if args.example_index is not None:
        if args.example_index < 1 or args.example_index > len(units):
            print(
                f"ERROR: --example-index {args.example_index} out of range (found {len(units)} storyboard block(s)).",
                file=sys.stderr,
            )
            return 2
        selected = [units[args.example_index - 1]]
    elif args.all_blocks or len(units) == 1:
        selected = units
    else:
        selected = units

    results = [
        validate_unit(
            label=label,
            decl_ctx=decl_ctx,
            prompt_body=body,
            duration_override=args.duration,
            mode_arg=args.mode,
        )
        for label, decl_ctx, body in selected
    ]

    all_ok = all(r.ok(strict=args.strict) for r in results)

    if args.json_output:
        payload = {
            "ok": all_ok,
            "strict": args.strict,
            "results": [r.to_dict(strict=args.strict) for r in results],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_human_report(results, strict=args.strict)

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
