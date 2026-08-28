"""Causal diagnostic agent with explicit tools and replayable state transitions."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Callable

from .evidence import Evidence, extract_evidence
from .taxonomy import ROOT_CAUSES
from .verifier import Verification, verify


@dataclass(frozen=True)
class HypothesisRule:
    positive: dict[str, float]
    symptom_if: dict[str, tuple[str, ...]] = field(default_factory=dict)


RULES: dict[str, HypothesisRule] = {
    "courant_instability": HypothesisRule(
        {"high_courant": 4.0, "floating_point": 0.5},
        {"high_courant": ("reverse_flow", "negative_state", "unbounded_scheme", "overshoot")},
    ),
    "mesh_non_orthogonality": HypothesisRule(
        {"non_orthogonal": 5.0, "mesh_failure": 4.0, "solver_stalled": 0.5}
    ),
    "boundary_condition_inconsistency": HypothesisRule(
        {"reverse_flow": 5.0, "mass_error": 2.5, "high_courant": 0.5}
    ),
    "turbulence_wall_treatment_mismatch": HypothesisRule(
        {"wall_function": 3.0, "high_y_plus": 5.0}
    ),
    "linear_solver_stagnation": HypothesisRule(
        {"strict_tolerance": 5.0, "solver_stalled": 3.0, "residual_oscillation": 0.25}
    ),
    "under_relaxation_instability": HypothesisRule(
        {"relaxation_high": 4.0, "residual_oscillation": 3.0}
    ),
    "invalid_thermophysical_state": HypothesisRule(
        {"negative_state": 7.0, "floating_point": 0.5, "high_courant": 0.25}
    ),
    "steady_transient_mismatch": HypothesisRule(
        {"steady_solver": 3.5, "transient_signal": 4.0, "residual_oscillation": 0.5}
    ),
    "initialization_inconsistency": HypothesisRule({"dimension_error": 7.0}),
    "mass_imbalance": HypothesisRule({"mass_error": 5.0, "reverse_flow": 0.5}),
    "reference_pressure_missing": HypothesisRule({"pressure_singular": 7.0}),
    "numerical_scheme_overshoot": HypothesisRule(
        {"unbounded_scheme": 5.0, "overshoot": 5.0, "high_courant": 0.25, "floating_point": 0.25}
    ),
}


PREFERRED_SIGNALS: dict[str, tuple[str, ...]] = {
    "courant_instability": ("high_courant",),
    "mesh_non_orthogonality": ("non_orthogonal", "mesh_failure"),
    "boundary_condition_inconsistency": ("reverse_flow", "mass_error"),
    "turbulence_wall_treatment_mismatch": ("wall_function", "high_y_plus"),
    "linear_solver_stagnation": ("strict_tolerance", "solver_stalled"),
    "under_relaxation_instability": ("relaxation_high", "residual_oscillation"),
    "invalid_thermophysical_state": ("negative_state",),
    "steady_transient_mismatch": ("steady_solver", "transient_signal"),
    "initialization_inconsistency": ("dimension_error",),
    "mass_imbalance": ("mass_error",),
    "reference_pressure_missing": ("pressure_singular",),
    "numerical_scheme_overshoot": ("unbounded_scheme", "overshoot"),
}


@dataclass
class Trajectory:
    case_id: str
    events: list[dict[str, object]] = field(default_factory=list)

    def record(self, stage: str, payload: dict[str, object]) -> None:
        self.events.append({"sequence": len(self.events) + 1, "stage": stage, **payload})

    def write(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "\n".join(json.dumps(event, sort_keys=True) for event in self.events) + "\n",
            encoding="utf-8",
        )


def _signal_inventory(evidence: list[Evidence]) -> set[str]:
    return {signal for item in evidence for signal in item.signals}


def rank_hypotheses(evidence: list[Evidence]) -> list[tuple[str, float, list[str]]]:
    inventory = _signal_inventory(evidence)
    ranked: list[tuple[str, float, list[str]]] = []
    for code, rule in RULES.items():
        score = 0.0
        notes: list[str] = []
        for signal, weight in rule.positive.items():
            if signal not in inventory:
                continue
            blockers = rule.symptom_if.get(signal, ())
            active_blockers = [blocker for blocker in blockers if blocker in inventory]
            if active_blockers:
                score -= weight
                notes.append(f"{signal} treated as symptom because {','.join(active_blockers)} is present")
            else:
                score += weight
                notes.append(f"{signal} supports hypothesis (+{weight:g})")
        ranked.append((code, score, notes))
    return sorted(ranked, key=lambda item: (-item[1], item[0]))


def _supporting_evidence(code: str, evidence: list[Evidence]) -> list[Evidence]:
    preferred = PREFERRED_SIGNALS[code]
    selected: list[Evidence] = []
    for signal in preferred:
        matches = [item for item in evidence if signal in item.signals and item not in selected]
        if signal in {"relaxation_high", "residual_oscillation", "solver_stalled"}:
            matches = list(reversed(matches))
        limit = 2 if signal in {"dimension_error", "pressure_singular"} else 1
        selected.extend(matches[:limit])
    return selected[:3]


def _confidence(ranking: list[tuple[str, float, list[str]]]) -> float:
    top = ranking[0][1]
    runner_up = ranking[1][1]
    margin = max(0.0, top - runner_up)
    return round(min(0.95, max(0.35, 0.58 + 0.045 * margin)), 2)


def _candidate(code: str, ranking: list[tuple[str, float, list[str]]], evidence: list[Evidence]) -> dict[str, object]:
    root = ROOT_CAUSES[code]
    supporting = _supporting_evidence(code, evidence)
    alternatives = [item[0] for item in ranking[1:3] if item[1] > 0]
    return {
        "root_cause": code,
        "title": root.title,
        "confidence": _confidence(ranking),
        "evidence_ids": [item.evidence_id for item in supporting],
        "recommended_actions": list(root.recommended_actions[:2]),
        "alternatives_considered": alternatives,
        "summary": (
            "The available evidence most strongly supports this as the initiating cause. "
            "The workflow separately down-ranked downstream symptoms."
        ),
        "human_approval_required": True,
    }


def diagnose(
    case_dir: Path,
    *,
    trajectory_path: Path | None = None,
    verifier: Callable[[dict[str, object], list[Evidence]], Verification] = verify,
) -> dict[str, object]:
    metadata = json.loads((case_dir / "case.json").read_text(encoding="utf-8"))
    trajectory = Trajectory(str(metadata["case_id"]))

    evidence = extract_evidence(case_dir)
    trajectory.record(
        "tool:evidence_extraction",
        {"evidence_count": len(evidence), "evidence": [item.to_dict() for item in evidence]},
    )

    ranking = rank_hypotheses(evidence)
    trajectory.record(
        "agent:hypothesis_ranking",
        {
            "ranking": [
                {"root_cause": code, "score": score, "reasoning": notes}
                for code, score, notes in ranking
                if score != 0
            ]
        },
    )

    prediction = _candidate(ranking[0][0], ranking, evidence)
    trajectory.record("agent:candidate", {"prediction": prediction})
    result = verifier(prediction, evidence)
    trajectory.record("tool:verification", {"accepted": result.accepted, "errors": list(result.errors)})

    if not result.accepted:
        trajectory.record("agent:feedback_retry", {"feedback": list(result.errors)})
        prediction = _candidate(ranking[1][0], ranking[1:] + ranking[:1], evidence)
        result = verifier(prediction, evidence)
        trajectory.record(
            "tool:verification_retry", {"accepted": result.accepted, "errors": list(result.errors)}
        )
    if not result.accepted:
        raise ValueError(f"diagnosis failed verification: {result.errors}")

    trajectory.record("agent:final", {"prediction": prediction})
    if trajectory_path:
        trajectory.write(trajectory_path)
    return prediction
