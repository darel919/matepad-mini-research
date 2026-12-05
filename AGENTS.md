# Agent operating rules

## Mission

Advance documented, reproducible, software-only research toward owner-controlled OS support for the Huawei MatePad Mini. Primary target is the owner's MLR-W09 on HarmonyOS 4.3.0.118(C301E3R1P2). Other models/firmware are separate targets until verified. Preserve the working tablet above all milestones.

## Research subject

The research subject is the tablet and its firmware. The owner's Mac that runs the agent (the host) is not part of the research.

- Do not record, analyze, compare, or cite host hardware, CPU architecture, OS version, disk space, memory, or hostname. Do not use them to explain a result.
- Record only the tool name and version needed to reproduce a command. Do not add host details around it.
- When a step cannot run because of the host, write exactly `due to the host environment, unable to <step>.` Do not name the host cause.
- Journal that blocked step with the same wording. It is a blocker on the step, not a finding about the tablet.

## Non-negotiable boundaries

- Never disassemble the tablet or request test points, soldering, hardware probing, voltage/clock manipulation or chip removal. No exceptions on the owner's unit.
- Default to offline source/firmware metadata analysis and strictly read-only ADB queries. Only the owner authorizes access to the connected device. Never target a different device or service.
- No automatic privilege escalation, exploit execution, brute-force attempts, flashing, erasing, unlocking, relocking, downgrading, sideloading, partition writes, root commands, remounts, security setting changes, or rebooting into special modes. Stop and request explicit approval before any state-changing experiment; document risks, prerequisites, exact scope, and verified restoration options. No unverified experiment that risks permanent damage on this device.
- Do not treat a shell restriction as permission to bypass it. Record denial as a result. No attacks on third-party devices or services. Report newly discovered vulnerabilities responsibly; do not publish sensitive exploit details, secrets or private keys.
- Never contact Huawei, Huawei Support, or an authorized service provider for this research. Do not recommend outreach as a next action. Use public sources and record inaccessible information as unknown or blocked.
- No publication of serials, identifiers, account numbers, MACs, network data, personal paths, tokens, user data, or raw dumps. Prefer allowlisted metadata. Keep private artifacts outside Git. Never use the public repository as a scratchpad for private logs.

## Workflow

1. Read README, baseline, roadmap and latest journal. Review existing evidence before repeating experiments.
2. Define one research question and expected observable result. Identify model, region, firmware, tool versions and risk. Prefer documentation and offline inspection first.
3. Record exact safe commands, stdout/stderr or a sanitized extract, date, tool versions, exit status if captured, and artifact provenance. Do not fabricate missing output. Treat downloaded files as untrusted; do not execute vendor or community binaries automatically.
4. Label statements **Observed**, **External**, **Inference**, **Hypothesis**, **Unknown** or **Not tested**. Cite stable URL or relative evidence file; for external sources include access date, and pin commits when available. Distinguish published claims from independently reproduced results.
5. Append a dated journal entry with failures, changes in conclusions, blockers and next experiment. Update the baseline only with evidence; preserve historical entries. Keep tasks small and commits focused.
6. Before publication, review diffs, privacy, licenses and risk. Never claim a method works until hardware evidence exists. State which agent/model contributed when known, and whether a human validated the result. Human review remains required for risky actions and release claims.

## Documentation conventions

Use ISO dates, exact device/firmware IDs, relative evidence references, and concise tables. Record unknowns, not invented estimates. Prefer lightweight Python standard library or shell for tooling; no extra dependency without a justified need. Add tests for parsers using synthetic fixtures and never silently drop errors. Do not add implementation scaffolding for a ROM until there is an evidence-backed need.
