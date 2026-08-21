# SkillsFuture Assessment Project Coach

One project-adaptive Codex skill for the complete Agentic AI Foundations
assessment workflow: detect the learner's real project, map LO1-LO6 evidence,
coach missing evidence, check readiness and safety, prepare the professional
Word portfolio, and guide final submission.

## Skill

```text
skills/assessment-submission-coach
```

The skill includes:

- Project detection and cross-folder LO evidence mapping.
- Step-by-step coaching for missing LO1-LO6 evidence.
- Project-neutral evidence templates and scaffold helper.
- Assessment readiness and safety checks.
- Professional Word portfolio structure.
- Approval-gated Gmail submission guidance.

Assessments use a foundation-level minimum viable pass by default: concise
learner evidence, local runs, text logs, chat records, and clearly labelled
simulations are acceptable. Production deployment, live scheduling, external
integrations, screenshots, and independent benchmarks are development notes
when equivalent evidence exists. Safety remains a mandatory pass.

## Install

### Windows PowerShell

```powershell
git clone https://github.com/nexiusdev/skillsfuture-assessment-coach.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.codex\skills" | Out-Null
Copy-Item -Recurse -Force ".\skillsfuture-assessment-coach\skills\assessment-submission-coach" "$env:USERPROFILE\.codex\skills\assessment-submission-coach"
```

### macOS Or Linux

```bash
git clone https://github.com/nexiusdev/skillsfuture-assessment-coach.git
mkdir -p "$HOME/.codex/skills"
cp -R ./skillsfuture-assessment-coach/skills/assessment-submission-coach "$HOME/.codex/skills/assessment-submission-coach"
```

Restart Codex if the skill does not appear immediately.

## Verify

Confirm this file exists:

```text
~/.codex/skills/assessment-submission-coach/SKILL.md
```

On Windows:

```text
C:\Users\<your-name>\.codex\skills\assessment-submission-coach\SKILL.md
```

## Prompt Codex To Install

```text
Install the assessment-submission-coach skill from:
https://github.com/nexiusdev/skillsfuture-assessment-coach

Copy skills/assessment-submission-coach into my Codex skills directory and
confirm its SKILL.md and bundled scripts are installed.
```

## Use

```text
Use $assessment-submission-coach to detect the project I worked on, assess its
LO1-LO6 evidence, and coach me through any missing evidence.
```

The final learner submission should be one professional Microsoft Word `.docx`
portfolio using only dummy or anonymized data.

## Safety

Do not include personal data, confidential client information, credentials,
private URLs, or unredacted screenshots in learner evidence or submissions.
