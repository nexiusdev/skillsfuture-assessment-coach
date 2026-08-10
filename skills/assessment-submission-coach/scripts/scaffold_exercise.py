#!/usr/bin/env python3
"""Create project-neutral LO1-LO6 assessment evidence starter files."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def detect_project_name(project_root: Path) -> tuple[str, str]:
    package_json = project_root / "package.json"
    if package_json.is_file():
        try:
            data = json.loads(package_json.read_text(encoding="utf-8"))
            if isinstance(data.get("name"), str) and data["name"].strip():
                return data["name"].strip(), "package.json"
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            pass

    for name in ("README.md", "README.txt", "README"):
        readme = project_root / name
        if not readme.is_file():
            continue
        try:
            text = readme.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        heading = re.search(r"^#\s+(.+?)\s*$", text, re.MULTILINE)
        if heading:
            return heading.group(1).strip(), name

    return project_root.name, "folder name"


def templates(project_name: str, detected_from: str) -> dict[str, str]:
    return {
        "project-profile.md": f"""# Detected Project Profile

Project Name: {project_name}
Detected From: {detected_from}
Domain: Missing
Problem Addressed: Missing
Intended Users: Missing
Learner Role and Contribution: Missing
Main Workflow: Missing
Inputs: Missing
Outputs: Missing
Tools: Missing
Evidence Sources: Missing
""",
        "LO1-workflow-improvement.md": """# LO1 Workflow Improvement

Workflow Name: Missing
Business or Operational Area: Missing
Current Pain Point or Opportunity: Missing
Baseline Frequency: Missing
Average Time Per Run: Missing
Dependencies: Missing
Constraints: Missing
Relevant AI Concept or Use Case: Missing
Target Success Metric or ROI: Missing
Evidence Sources: Missing
""",
        "LO2-duo-and-reusable-skill.md": """# LO2 DUO and Reusable Skill

## Discover
- Context found in project files: Missing
- Additional learner questions and answers: Missing
- Inputs, users, constraints, examples, and risks: Missing

## Understand
- Confirmed assumptions: Missing
- Rules and output expectations: Missing
- Learner confirmation: Missing

## Output
- Real-project deliverable path: Missing
- Learner accuracy feedback: Missing
- Revision and final acceptance: Missing

## Reusable Behavior
- Skill or plugin path: Missing
- Role and boundaries: Missing
- Workflow steps: Missing
- Required inputs and fixed output: Missing
- Knowledge list: Missing
- Refusal or escalation rules: Missing
""",
        "LO2-test-cases.md": """# LO2 Test Cases

## Normal
- Input: Missing
- Expected behavior: Missing
- Actual result: Missing
- Pass or fail: Missing

## Messy
- Input: Missing
- Expected behavior: Missing
- Actual result: Missing
- Pass or fail: Missing

## Edge Case
- Input: Missing
- Expected behavior: Missing
- Actual result: Missing
- Pass or fail: Missing
""",
        "LO3-helper-or-mini-app.md": """# LO3 AI Helper or Mini-App

Purpose and User: Missing
Relationship to Detected Workflow: Missing
Implementation Path or Link: Missing
Input Evidence: Missing
Output Evidence: Missing
Validation Rules: Missing
Handled Error Evidence: Missing
Working Run or Screenshot Evidence: Missing
Known Limitations: Missing
""",
        "LO4-automation-and-observability.md": """# LO4 Automation and Observability

Trigger: Missing
Conditions or Branches: Missing
Actions: Missing
Logging: Missing
Successful Run Evidence: Missing
Failure Handling: Missing
Alert Evidence: Missing
Simulation Label, if applicable: Missing
""",
        "LO5-controlled-agent-scope.md": """# LO5 Controlled Agent Scope

Goals: Missing
Non-Goals: Missing
Allowed Tools and Data: Missing
Action Limits: Missing
Human Approval Checkpoints: Missing
Escalation Conditions: Missing
Refusal Conditions: Missing
""",
        "LO6-safety-and-governance.md": """# LO6 Safety and Governance

- [ ] Assessment artifacts use dummy or anonymized data.
- [ ] No personal, confidential, or client-sensitive data is exposed.
- [ ] Screenshots and logs are redacted.
- [ ] No keys, tokens, passwords, private URLs, or `.env` files are exposed.
- [ ] Credential handling is documented.
- [ ] Tools use least-privilege access.
- [ ] High-risk actions require human approval.

Safety Notes: Missing
Evidence Sources: Missing
Unresolved Issues: Missing
""",
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path, help="Detected learner project folder")
    parser.add_argument(
        "--evidence-dir",
        default="assessment-evidence",
        help="Project-relative evidence folder name (default: assessment-evidence)",
    )
    parser.add_argument(
        "--project-name",
        help="Confirmed project name; otherwise infer from package.json, README, or folder name",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    project_root = args.project_root.resolve()
    if not project_root.is_dir():
        print(f"error: project folder does not exist: {project_root}", file=sys.stderr)
        return 2

    evidence_dir = (project_root / args.evidence_dir).resolve()
    try:
        evidence_dir.relative_to(project_root)
    except ValueError:
        print("error: evidence folder must remain inside the project folder", file=sys.stderr)
        return 2

    if args.project_name:
        project_name, detected_from = args.project_name.strip(), "learner-confirmed value"
    else:
        project_name, detected_from = detect_project_name(project_root)

    evidence_dir.mkdir(parents=True, exist_ok=True)
    created: list[str] = []
    skipped: list[str] = []
    for filename, content in templates(project_name, detected_from).items():
        target = evidence_dir / filename
        if target.exists():
            skipped.append(filename)
            continue
        target.write_text(content, encoding="utf-8")
        created.append(filename)

    print(f"project={project_name}")
    print(f"evidence_folder={evidence_dir}")
    print(f"created={len(created)}")
    for filename in created:
        print(f"  + {filename}")
    print(f"skipped_existing={len(skipped)}")
    for filename in skipped:
        print(f"  = {filename}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
