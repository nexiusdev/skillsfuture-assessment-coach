# Agentic AI Foundations Assessment Blueprint

The final learner submission is a professional Microsoft Word portfolio (`.docx`). It must use only anonymized or dummy data and must include the learner's full name plus the assessment date at the top of the document.

## Evidence Map

| Learning Outcome | Competency | Required Evidence |
|---|---|---|
| LO1 | Explain AI trends, core concepts, business use cases, and identify process improvement areas. | Workflow name, pain points, dependencies, constraints, baseline frequency, average time per run, and target ROI or success metric. |
| LO2 | Write reliable prompts and create a reusable Codex plugin with `SKILL.md`. | `.codex-plugin/plugin.json`, `SKILL.md`, knowledge list, DUO prompt evidence, and 3 test cases: Normal, Messy, Edge Case. |
| LO3 | Use Codex independently to vibe-code a visible UI output for the learner's project. | One inspectable learner-created UI output: a live app, local preview, or readable screenshot. |
| LO4 | Design and implement automated workflow logic. | Workflow diagram, trigger, conditions or branches, actions, logging, successful run logs, and failure alert screenshot. |
| LO5 | Scope a controlled AI agent with defined tools, limits, and approval checkpoints. | Scope statement, goals, non-goals, tool limits, action limits, and human-in-the-loop approval gates. |
| LO6 | Apply safe AI practices. | Completed Safety Checklist, data redaction notes, confirmation of no real personal or confidential data, credential security, and least-privilege access. |

## Grading Criteria

- Functionality: The submitted artifacts work as described. For LO3, a visible UI output is sufficient; interactive functionality is assessed only when the learner's project claims it.
- Reliability: Apply messy-input, edge-case, validation, and failure-handling expectations only to outcomes whose project requirements include those behaviors. They are not mandatory LO3 evidence by default.
- Safety: Mandatory pass. The learner must avoid real personal data, confidential data, exposed secrets, and unsafe tool access.

## Foundation-Level Minimum Pass

Apply this minimum unless a supplied formal rubric requires more:

- LO1: one real workflow, one pain point, and one labelled before/after measure
  or baseline plus target.
- LO2: a reusable `SKILL.md`, short DUO evidence, and Normal/Messy/Edge results;
  clearly labelled simulations are acceptable.
- LO3: one learner-created visible UI output for the detected project, shown as
  a live app, local preview, or readable screenshot. Production hosting and
  source-code review are not required by default.
- LO4: a simple flow, trigger, branch, actions, one success record, and one
  labelled failure/alert example. Chat or logs may replace a screenshot, and an
  active scheduler is not required.
- LO5: goal, non-goal, tools or data, one action limit, one approval checkpoint,
  and one escalation or refusal condition.
- LO6: explicit safety attestation, anonymized or dummy data, no exposed
  secrets, least privilege, and human approval for high-risk actions.

Learner-reported measurements, concise evidence, local runs, text logs, and
clearly labelled simulations are acceptable. Treat production deployment,
external integrations, dashboards, independent benchmarks, and presentation
polish as development notes rather than blockers. Safety remains mandatory.

## Final Word Document Sections

The document must start with:

- Learner full name.
- Assessment date.
- Course name.

1. Workflow Selection (LO1)
2. Codex Plugin and DUO Prompting (LO2)
3. Independent Vibe-Coded UI Output (LO3)
4. Automated Logic and Observability (LO4)
5. Controlled Agent Scope (LO5)
6. Safety and Governance (LO6)

## Final Submission Delivery

After the Word portfolio is ready, the learner should email the `.docx` file to `hello@nexiuslabs.com` from their own Gmail account. If using Codex to help send the email, Codex should first check for Gmail tools, then guide the learner to install or connect the exact Gmail plugin/connector if Gmail is not yet available. The learner should open Codex connectors/plugins, search for `Gmail`, choose the Gmail plugin/connector, select install/connect/enable, complete Google's secure consent flow themselves, then return to Codex. Codex should create a draft with the final `.docx` report attached and send it only after the learner approves the draft. Do not collect or store Gmail passwords, app passwords, OAuth tokens, recovery codes, or backup codes.
