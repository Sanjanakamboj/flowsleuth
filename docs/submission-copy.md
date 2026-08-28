# HackerEarth submission copy

Replace the remaining bracketed video URL only after the recording is published.

## Title

FlowSleuth - Evidence-Bound CFD Failure Diagnosis

## Optional team synopsis

Building auditable engineering agents that distinguish initiating failures from downstream symptoms and keep consequential actions under qualified-human control.

## Description

FlowSleuth is a read-only diagnostic agent for CFD engineers investigating failed, stalled, or unsafe OpenFOAM-style runs. Instead of repeating the loudest final error, it cross-references solver logs, numerical controls, mesh checks, boundary conditions, and physical-property evidence to identify the initiating cause.

The workflow uses five explicit stages: immutable file-and-line evidence extraction, causal hypothesis ranking, candidate selection, deterministic verification, and release of a human-reviewable report. The verifier independently recomputes the causal winner, rejects invented or semantically irrelevant citations, restricts remediation to an approved action taxonomy, caps unsupported certainty, and requires qualified-human approval. Weak or ambiguous unfamiliar inputs produce `insufficient_evidence` rather than a forced answer. Uploaded folders are processed through an isolated temporary text copy and the original case is never modified or rerun.

We fixed a 12-case synthetic CFD benchmark and keyword baseline before implementing the advanced workflow. Both systems receive identical case files and are scored by the same deterministic primary metric: 50% initiating diagnosis, 25% evidence, 15% bounded remediation, and 10% confidence calibration.

- Keyword baseline: 63.42/100 and 8/12 initiating causes correct
- Verified causal agent: 98.48/100 and 12/12 correct
- Measured improvement: +35.06 points
- Reproducibility: five repeated runs produce one identical digest per workflow
- Runtime cost: zero API cost; Python standard library only

The challenging cascade case contains high Courant numbers and a final floating-point exception. The baseline follows that downstream symptom. FlowSleuth instead cites `system/fvSchemes:L3` and `solver.log:L5` to identify an unbounded convection scheme as the initiating overshoot source.

The submission includes the complete source, fixed benchmark and labels, deterministic scorer, baseline, agent v1/v2 trajectories, development trajectory, adversarial regression suite, repeatability evidence, clean-environment reproduction commands, technical references, Improvement Changelog, and an independent CFD review protocol. Independent reviewer results will be reported exactly as returned and are not claimed until complete.

Repository: https://github.com/Sanjanakamboj/flowsleuth

Reproduction starts with: `python3 scripts/demo_summary.py`

Hot take: in engineering workflows, adding another agent is often less valuable than shrinking what the existing agent is allowed to claim. FlowSleuth's strongest reliability gain came from immutable evidence IDs and a deterministic verifier, not from additional autonomous components.

## Video URL

[VIDEO_URL]

## Source-code upload

Upload the verified `flowsleuth-source-<commit>.zip` archive from `deliverables/`.

The live form reports a 50 MB maximum.
