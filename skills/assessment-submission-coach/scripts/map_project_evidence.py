#!/usr/bin/env python3
"""Map artifacts in a Codex project folder to LO1-LO6 evidence candidates."""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree


IGNORED_DIRS = {
    ".git", ".idea", ".next", ".venv", ".vscode", "__pycache__",
    "build", "coverage", "dist", "node_modules", "vendor",
}
TEXT_EXTENSIONS = {
    ".css", ".csv", ".html", ".ini", ".js", ".json", ".jsx", ".log",
    ".md", ".mjs", ".py", ".rst", ".sh", ".sql", ".toml", ".ts",
    ".tsx", ".txt", ".xml", ".yaml", ".yml",
}
IMAGE_EXTENSIONS = {".gif", ".jpeg", ".jpg", ".png", ".svg", ".webp"}
MAX_TEXT_BYTES = 1_000_000
REFERENCE_NAME_MARKERS = ("blueprint", "class-flow", "evidence-map", "scaffold", "template")


@dataclass(frozen=True)
class Signal:
    label: str
    pattern: re.Pattern[str]
    weight: int = 1


def signal(label: str, pattern: str, weight: int = 1) -> Signal:
    return Signal(label, re.compile(pattern, re.IGNORECASE | re.MULTILINE), weight)


LO_SIGNALS: dict[str, list[Signal]] = {
    "LO1": [
        signal("workflow selection path", r"workflow[-_ ]selection|assessment[-_ ]notes", 3),
        signal("workflow and business context", r"workflow name|business (area|type|use case)"),
        signal("pain point", r"pain point|current problem|process improvement"),
        signal("baseline", r"baseline|frequency|time per run|manual process"),
        signal("dependencies or constraints", r"dependenc|constraint"),
        signal("success measure", r"\broi\b|success metric|target outcome|reduce .* (time|rework)"),
        signal("AI concepts or trends", r"AI trends|core concepts|business use cases"),
    ],
    "LO2": [
        signal("plugin or prompt path", r"(^|/)(plugin|prompts?)(/|$)|\.codex-plugin", 3),
        signal("Codex skill file", r"(^|/)skill\.md$", 4),
        signal("plugin manifest", r"plugin\.json", 4),
        signal("DUO prompting", r"\bDUO\b|Discover.+Understand.+Output", 2),
        signal("prompt design", r"prompt|required inputs?|fixed output|knowledge list"),
        signal("test cases", r"normal.+messy.+edge|edge case|expected behavior|pass/fail"),
        signal("agent boundaries", r"refusal|escalation rule|boundaries"),
    ],
    "LO3": [
        signal("mini-app path", r"lo3|mini[-_ ]?app|web[-_ ]?app|(^|/)(src|app)(/|$)", 3),
        signal("app package or entrypoint", r"package\.json|index\.html|app\.(py|js|jsx|ts|tsx)", 2),
        signal("input interface", r"input screen|<form|textarea|file upload|type=[\"']file|submit"),
        signal("output or history", r"output screen|history|historical|retrieve|search|filter"),
        signal("validation", r"validation|required field|invalid|error state|handled error"),
        signal("persistence", r"localStorage|database|json file|persist|storage"),
        signal("app proof", r"app link|screenshot|local run|deployment"),
    ],
    "LO4": [
        signal("automation path", r"(^|/)(automation|workflows?)(/|$)", 3),
        signal("workflow diagram", r"workflow[-_ ]diagram|flowchart|sequenceDiagram", 3),
        signal("trigger and branching", r"trigger|condition|branch|decision"),
        signal("actions", r"actions?|steps?"),
        signal("logging", r"run[-_ ]log|logging|timestamp|status"),
        signal("failure handling", r"failure alert|failed run|on error|notification"),
        signal("successful run", r"successful run|status.?[:=].?(success|completed)"),
    ],
    "LO5": [
        signal("governance path", r"(^|/)(governance|scope|runbooks?)(/|$)", 3),
        signal("controlled scope", r"controlled agent|scope statement|agent scope", 2),
        signal("goals and non-goals", r"non-goals?|out of scope|goals?"),
        signal("tool limits", r"tool (permissions?|limits?|access)|allowed tools"),
        signal("action limits", r"action limits?|must not|prohibited actions?"),
        signal("human approval", r"human[- ]in[- ]the[- ]loop|approval gate|human approval|explicit approval", 2),
    ],
    "LO6": [
        signal("safety path", r"(^|/)(safety|security|redaction)(/|$)|\.gitignore$", 3),
        signal("safety checklist", r"safety[-_ ]checklist|safe AI practices", 3),
        signal("dummy or anonymized data", r"dummy data|anonymi[sz]ed|no real personal"),
        signal("redaction or privacy", r"redact|PDPA|personal data|confidential data"),
        signal("credential security", r"credential|API key|token|password|secret|\.env"),
        signal("least privilege", r"least[- ]privilege|minimum permissions?", 2),
        signal("high-risk approval", r"high[- ]risk.+approval|approval.+high[- ]risk"),
    ],
}

REQUIREMENT_LABELS = {
    "LO1": ["workflow and business context", "pain point", "baseline", "dependencies or constraints", "success measure"],
    "LO2": ["Codex skill file", "plugin manifest", "DUO prompting", "test cases"],
    "LO3": ["input interface", "output or history", "validation", "app proof"],
    "LO4": ["workflow diagram", "trigger and branching", "logging", "failure handling", "successful run"],
    "LO5": ["controlled scope", "goals and non-goals", "tool limits", "action limits", "human approval"],
    "LO6": ["safety checklist", "dummy or anonymized data", "redaction or privacy", "credential security", "least privilege"],
}

SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\b(?:sk|rk)-[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"(?i)(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)\s*[:=]\s*[\"']?[^\s\"']{8,}"),
]


def normalize_path(path: Path) -> str:
    return path.as_posix().lower()


def artifact_role_hint(path: Path) -> str:
    parts = {part.lower() for part in path.parts[:-1]}
    lower_name = path.name.lower()
    if "references" in parts or "templates" in parts or any(marker in lower_name for marker in REFERENCE_NAME_MARKERS):
        return "reference-or-template"
    if path.suffix.lower() in IMAGE_EXTENSIONS:
        return "visual-evidence-candidate"
    return "project-artifact-candidate"


def extract_docx(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml")
        root = ElementTree.fromstring(xml)
        return " ".join(node.text or "" for node in root.iter() if node.tag.endswith("}t"))
    except (KeyError, OSError, ValueError, zipfile.BadZipFile, ElementTree.ParseError):
        return ""


def extract_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        return extract_docx(path)
    if path.suffix.lower() not in TEXT_EXTENSIONS:
        return ""
    try:
        with path.open("rb") as handle:
            raw = handle.read(MAX_TEXT_BYTES + 1)
        if len(raw) > MAX_TEXT_BYTES:
            raw = raw[:MAX_TEXT_BYTES]
        return raw.decode("utf-8", errors="replace")
    except OSError:
        return ""


def iter_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part.lower() in IGNORED_DIRS for part in path.relative_to(root).parts[:-1]):
            continue
        yield path


def scan_root(root: Path, root_label: str) -> tuple[list[dict], list[dict]]:
    records: list[dict] = []
    safety_flags: list[dict] = []
    for path in iter_files(root):
        relative = path.relative_to(root)
        path_text = normalize_path(relative)
        content = extract_text(path)
        searchable = f"{path_text}\n{content[:MAX_TEXT_BYTES]}"
        matches: dict[str, dict] = {}
        for lo, signals in LO_SIGNALS.items():
            reasons = []
            score = 0
            for item in signals:
                if item.pattern.search(searchable):
                    score += item.weight
                    reasons.append(item.label)
            if score >= 2:
                matches[lo] = {"score": score, "signals": reasons}

        # Screenshots and other images need filename-based evidence and manual review.
        if path.suffix.lower() in IMAGE_EXTENSIONS and matches:
            for match in matches.values():
                match["signals"].append("visual artifact; manual inspection required")

        if matches:
            ordered = sorted(matches.items(), key=lambda item: (-item[1]["score"], item[0]))
            records.append({
                "root": root_label,
                "path": relative.as_posix(),
                "artifact_role": artifact_role_hint(relative),
                "primary_lo": ordered[0][0],
                "matches": {key: value for key, value in ordered},
            })

        lower_name = path.name.lower()
        flag_reasons = []
        if lower_name == ".env" or (lower_name.startswith(".env.") and not lower_name.endswith((".example", ".sample"))):
            flag_reasons.append("environment file requires secret review")
        if content and any(pattern.search(content) for pattern in SECRET_PATTERNS):
            flag_reasons.append("possible embedded credential; value suppressed")
        if flag_reasons:
            safety_flags.append({"root": root_label, "path": relative.as_posix(), "reasons": flag_reasons})
    return records, safety_flags


def add_unique_root(roots: list[tuple[str, Path]], label: str, path: Path) -> None:
    resolved = path.resolve()
    if any(existing.resolve() == resolved for _, existing in roots):
        return
    unique_label = label
    suffix = 2
    labels = {existing_label for existing_label, _ in roots}
    while unique_label in labels:
        unique_label = f"{label}-{suffix}"
        suffix += 1
    roots.append((unique_label, resolved))


def summarize(records: list[dict]) -> dict[str, dict]:
    by_lo: dict[str, list[dict]] = defaultdict(list)
    found_labels: dict[str, set[str]] = defaultdict(set)
    for record in records:
        for lo, match in record["matches"].items():
            by_lo[lo].append({
                "root": record["root"], "path": record["path"],
                "artifact_role": record["artifact_role"],
                "score": match["score"], "signals": match["signals"],
            })
            found_labels[lo].update(match["signals"])

    summary = {}
    for lo in LO_SIGNALS:
        requirements = REQUIREMENT_LABELS[lo]
        covered = [label for label in requirements if label in found_labels[lo]]
        candidates = sorted(by_lo[lo], key=lambda item: (-item["score"], item["root"], item["path"]))
        if not candidates:
            status = "missing"
        elif len(covered) == len(requirements):
            status = "candidate-complete"
        else:
            status = "partial"
        summary[lo] = {
            "status": status,
            "covered_indicators": covered,
            "missing_indicators": [label for label in requirements if label not in covered],
            "candidates": candidates,
        }
    return summary


def render_markdown(payload: dict) -> str:
    lines = [
        "# Codex Project LO Evidence Map",
        "",
        "> Automated classification produces evidence candidates, not an assessment decision. Read each cited artifact before confirming an LO.",
        "",
        "| LO | Scanner status | Strongest candidate artifacts | Missing indicators |",
        "|---|---|---|---|",
    ]
    for lo, item in payload["learning_outcomes"].items():
        candidates = item["candidates"][:5]
        found = "<br>".join(f"`{c['root']}:{c['path']}` (score {c['score']}; {c['artifact_role']})" for c in candidates) or "None"
        missing = ", ".join(item["missing_indicators"]) or "None detected"
        lines.append(f"| {lo} | {item['status']} | {found} | {missing} |")

    lines.extend(["", "## Cross-Folder Recovery", ""])
    recovery = payload["cross_folder_recovery"]
    if recovery:
        lines.extend([
            "| LO | Main-folder status | Candidate evidence found elsewhere |",
            "|---|---|---|",
        ])
        for lo, item in recovery.items():
            paths = "<br>".join(f"`{candidate['root']}:{candidate['path']}`" for candidate in item["candidates"][:10])
            lines.append(f"| {lo} | {item['main_status']} | {paths} |")
    else:
        lines.append("- No missing or partial main-folder LO gained candidate evidence from the additional search folders.")

    lines.extend(["", "## Candidate Details", ""])
    for lo, item in payload["learning_outcomes"].items():
        lines.append(f"### {lo}")
        if not item["candidates"]:
            lines.extend(["", "- No candidate artifacts found.", ""])
            continue
        lines.append("")
        for candidate in item["candidates"][:10]:
            reasons = ", ".join(candidate["signals"])
            lines.append(f"- `{candidate['root']}:{candidate['path']}` [{candidate['artifact_role']}] - {reasons}")
        lines.append("")

    lines.extend(["## Safety Review Flags", ""])
    if payload["safety_flags"]:
        for flag in payload["safety_flags"]:
            lines.append(f"- `{flag['root']}:{flag['path']}` — {', '.join(flag['reasons'])}")
    else:
        lines.append("- No obvious credential-file or embedded-secret pattern was detected. This is not a full privacy or security scan.")
    lines.extend(["", "## Required Coach Follow-up", "", "1. Open and read the strongest candidates for every identified LO.", "2. Change `candidate-complete` to `confirmed` only when a learner-created artifact contains the required evidence.", "3. Treat `reference-or-template` files as requirement guidance, not proof, unless authorship and completed evidence are verified.", "4. Keep `partial`, `ambiguous`, `missing`, and `unsafe` distinct in the learner-facing report.", "5. Never infer screenshots, successful runs, approvals, or safety attestations from filenames alone."])
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path, help="Main Codex project folder to inspect")
    parser.add_argument("--lo3-root", type=Path, help="Optional separate LO3 mini-app project folder")
    parser.add_argument(
        "--additional-root", action="append", default=[], type=Path,
        help="Additional project folder to inspect; repeat for multiple folders",
    )
    parser.add_argument(
        "--search-root", action="append", default=[], type=Path,
        help="Inspect each immediate child folder of this bounded assessment workspace; repeatable",
    )
    parser.add_argument(
        "--target-lo", action="append", choices=tuple(LO_SIGNALS),
        help="Keep cross-folder candidates only for this missing LO; repeatable",
    )
    parser.add_argument(
        "--max-search-folders", type=int, default=25,
        help="Maximum immediate child folders accepted from each --search-root (default: 25)",
    )
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--output", type=Path, help="Write the report to this file instead of stdout")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.max_search_folders < 1:
        print("error: --max-search-folders must be at least 1", file=sys.stderr)
        return 2

    roots: list[tuple[str, Path]] = []
    add_unique_root(roots, "main", args.project_root)
    if args.lo3_root:
        add_unique_root(roots, "lo3", args.lo3_root)
    for index, root in enumerate(args.additional_root, start=1):
        add_unique_root(roots, f"additional-{index}:{root.name}", root)

    paths_to_validate = [root for _, root in roots] + list(args.search_root)
    for root in paths_to_validate:
        if not root.is_dir():
            print(f"error: folder does not exist or is not a directory: {root}", file=sys.stderr)
            return 2


    for search_root in args.search_root:
        children = sorted(
            (child for child in search_root.iterdir() if child.is_dir() and child.name.lower() not in IGNORED_DIRS),
            key=lambda child: child.name.lower(),
        )
        if len(children) > args.max_search_folders:
            print(
                f"error: {search_root} contains {len(children)} child folders; "
                f"raise --max-search-folders or choose a narrower search root",
                file=sys.stderr,
            )
            return 2
        for child in children:
            add_unique_root(roots, f"search:{child.name}", child)

    all_records = []
    all_flags = []
    main_records = []
    target_los = set(args.target_lo or LO_SIGNALS)
    for index, (label, root) in enumerate(roots):
        records, flags = scan_root(root.resolve(), label)
        if index == 0:
            main_records = records
        else:
            for record in records:
                record["matches"] = {
                    lo: match for lo, match in record["matches"].items() if lo in target_los
                }
            records = [record for record in records if record["matches"]]
        all_records.extend(records)
        all_flags.extend(flags)

    main_summary = summarize(main_records)
    combined_summary = summarize(all_records)
    recovery = {}
    for lo in LO_SIGNALS:
        other_candidates = [
            candidate for candidate in combined_summary[lo]["candidates"] if candidate["root"] != "main"
        ]
        if main_summary[lo]["status"] != "candidate-complete" and other_candidates:
            recovery[lo] = {
                "main_status": main_summary[lo]["status"],
                "candidates": other_candidates,
            }

    payload = {
        "roots": {label: str(root.resolve()) for label, root in roots},
        "target_los_for_cross_folder_search": sorted(target_los),
        "main_folder_learning_outcomes": main_summary,
        "learning_outcomes": combined_summary,
        "cross_folder_recovery": recovery,
        "safety_flags": all_flags,
    }
    output = json.dumps(payload, indent=2) + "\n" if args.format == "json" else render_markdown(payload)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
