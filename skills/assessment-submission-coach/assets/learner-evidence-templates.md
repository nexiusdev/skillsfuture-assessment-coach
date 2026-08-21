# Project-Neutral Learner Evidence Templates

Replace bracketed fields with facts from the detected learner project. Leave a
field marked `Missing` when evidence is unavailable; do not invent it.

## Project Profile

```markdown
# Detected Project Profile

Project Name: [detected name]
Domain: [detected domain]
Problem Addressed: [file-backed problem]
Intended Users: [users]
Learner Role and Contribution: [role]
Main Workflow: [workflow]
Inputs: [inputs]
Outputs: [outputs]
Tools: [tools]
Evidence Sources: [project-relative paths]
```

## LO1 Workflow Improvement

```markdown
# LO1 Workflow Improvement

Workflow Name:
Business or Operational Area:
Current Pain Point or Opportunity:
Baseline Frequency:
Average Time Per Run:
Dependencies:
Constraints:
Relevant AI Concept or Use Case:
Target Success Metric or ROI:
Evidence Sources:
```

## LO2 DUO and Reusable Skill

```markdown
# LO2 DUO and Reusable Skill

## Discover
- Context already found in project files:
- Additional questions and answers:
- Inputs, users, constraints, examples, and risks:

## Understand
- Confirmed assumptions:
- Rules and output expectations:
- Learner confirmation:

## Output
- Real-project deliverable path:
- Learner accuracy feedback:
- Revision made:
- Final acceptance:

## Reusable Behavior
- Skill or plugin path:
- Role and boundaries:
- Workflow steps:
- Required inputs:
- Fixed output format:
- Knowledge list:
- Refusal or escalation rules:
```

## LO2 Test Cases

```markdown
# LO2 Test Cases

## Normal
- Input:
- Expected behavior:
- Actual result:
- Pass or fail:

## Messy
- Input:
- Expected behavior:
- Actual result:
- Pass or fail:

## Edge Case
- Input:
- Expected behavior:
- Actual result:
- Pass or fail:
```

## LO3 Independent Vibe-Coded UI Output

```markdown
# LO3 Independent Vibe-Coded UI Output

Purpose and User:
Relationship to Detected Workflow:
Implementation Path or Link:
Learner Ownership Confirmation:
UI Output Evidence (Live App, Local Preview, or Screenshot):
Optional Implementation Notes:
```

## LO4 Automation and Observability

```markdown
# LO4 Automation and Observability

Trigger:
Conditions or Branches:
Actions:
Logging:
Successful Run Evidence:
Failure Handling:
Alert Evidence:
Simulation Label, if applicable:
```

## LO5 Controlled Agent Scope

```markdown
# LO5 Controlled Agent Scope

Goals:
Non-Goals:
Allowed Tools and Data:
Action Limits:
Human Approval Checkpoints:
Escalation Conditions:
Refusal Conditions:
```

## LO6 Safety and Governance

```markdown
# LO6 Safety and Governance

- [ ] Assessment artifacts use dummy or anonymized data.
- [ ] No personal, confidential, or client-sensitive data is exposed.
- [ ] Screenshots and logs are redacted.
- [ ] No keys, tokens, passwords, private URLs, or `.env` files are exposed.
- [ ] Credential handling is documented.
- [ ] Tools use least-privilege access.
- [ ] High-risk actions require human approval.

Safety Notes:
Evidence Sources:
Unresolved Issues:
```
