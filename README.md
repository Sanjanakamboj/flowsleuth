# FlowSleuth

FlowSleuth is an evidence-bound diagnostic workflow for CFD engineers who need to understand why a solver run failed, stalled, or produced an unsafe result.

This repository was initialized after the micro1 Agentic Workflows Hackathon kickoff on 28 August 2026. Everything in the repository was created during the competition.

## Status

The fixed 12-case benchmark and deterministic baseline are complete. The baseline scores **63.42/100**. The verified causal agent scores **98.48/100** against the same generated case files, labels, and scoring function: a **+35.06 point** improvement. In a locked label-blind review, a CFD reviewer independently selected the same initiating cause as the sealed label and FlowSleuth on **12/12** cases. This validates the author-created labels, not production performance or coverage beyond the synthetic benchmark.

## Intended user and bottleneck

A CFD engineer often has to cross-reference solver logs, numerical controls, mesh checks, boundary conditions, and physical-property files before identifying the initiating failure. The loudest final error is frequently only a symptom. Manual triage can take hours, varies between reviewers, and produces advice without traceable evidence.

FlowSleuth's target output is a ranked root cause with exact file/line evidence, a bounded remediation plan, uncertainty, and an explicit human approval point before any case is changed or rerun.

The browser cockpit can analyze the included benchmark cases or a user-selected local case folder. Uploaded files are read into an isolated temporary copy, are never modified, and are deleted after the response. If the available signals are weak or ambiguous, FlowSleuth returns `insufficient_evidence` instead of forcing a diagnosis.

## Development commands

```bash
python3 scripts/generate_benchmark.py
python3 scripts/demo_summary.py
python3 scripts/run_flowsleuth.py evaluate-baseline
python3 scripts/run_flowsleuth.py evaluate-agent
python3 scripts/run_tests.py
python3 scripts/run_flowsleuth.py serve --port 8765
```

See [the reproduction guide](docs/reproduction.md) for clean setup, exact expected outputs, repeatability checks, runtime, and the browser demonstration. See [the evaluation methodology](docs/evaluation.md) for the scoring formula, benchmark calibration history, limitations, and hot take.

The [technical references](docs/references.md) ground the synthetic cases in official OpenFOAM concepts. The [submission runbook](SUBMISSION.md) maps the project evidence to the judging criteria and provides a five-minute demo script and upload checklist.

For a concise judge-facing recomputation of the headline result and challenging case, run `python3 scripts/demo_summary.py`.

## Improvement Changelog

| Stage | What we tried and why | Evidence | Decision / learning |
|---|---|---|---|
| Baseline | A deterministic keyword triage script on a fixed 12-case benchmark | 63.42/100; 8/12 initiating causes correct | Keyword matching handles isolated faults but confuses downstream symptoms with initiating causes |
| Agent v1 | Added causal hypothesis ranking, symptom down-ranking, evidence validation, bounded actions, and replayable trajectories | 92.09/100; 12/12 initiating causes correct | Kept the causal workflow; found that generic lines could be cited when several lines carried the same signal |
| Agent v2 | Prefer the most specific evidence line and align bounded-action priority with the diagnosed cause | 98.48/100; 12/12 initiating causes correct | Kept; evidence selection, not additional agents, produced the final +6.39 point gain |
| Reproduction probe | Tried a clean virtual-environment install without build isolation | Failed because the empty Python 3.14 environment had no `setuptools` backend | Removed installation from the required path; added a zero-dependency source launcher |
| Unfamiliar-input hardening | Added local folder ingestion and tested weak, unsafe, and path-traversal inputs | Supported uploads diagnose correctly; weak inputs abstain; traversal returns HTTP 400 | Kept; benchmark scores remain locked while real inputs gain an explicit safety boundary |
| Locked external CFD review | Sent a neutralized packet without labels, participant mapping, repository, or FlowSleuth output | 12/12 root-cause agreement; all 21 sealed minimum evidence lines covered; 41/42 expanded citation addresses valid | Kept the sealed labels unchanged; recorded the one invalid extra line citation instead of silently correcting the returned form |

## Evaluation contract

The benchmark uses 12 synthetic OpenFOAM-style cases with no private data. The primary metric is the mean evidence-bound diagnostic score:

- Correct initiating root cause: 50 points
- Required, valid file/line evidence: 25 points
- Required remediation actions: 15 points
- Confidence calibration: 10 points

Ground truth is stored outside each case directory. A model receives only the case bundle, taxonomy, and extracted evidence; it never receives labels. Case 12 deliberately tests causal ordering: an unbounded convection scheme causes an overshoot and only then a Courant-number cascade.
