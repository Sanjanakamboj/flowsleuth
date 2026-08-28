"""Closed diagnostic taxonomy shared by the baseline, evaluator, and agent."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RootCause:
    code: str
    title: str
    recommended_actions: tuple[str, ...]


ROOT_CAUSES: dict[str, RootCause] = {
    "courant_instability": RootCause(
        "courant_instability",
        "Time step drives the Courant number beyond the stable range",
        ("reduce_time_step", "enable_adjustable_time_step", "set_max_courant"),
    ),
    "mesh_non_orthogonality": RootCause(
        "mesh_non_orthogonality",
        "Excessive mesh non-orthogonality destabilizes the discretization",
        ("repair_mesh", "increase_non_orthogonal_correctors", "rerun_mesh_checks"),
    ),
    "boundary_condition_inconsistency": RootCause(
        "boundary_condition_inconsistency",
        "Boundary conditions impose an inconsistent or over-constrained flow",
        ("audit_boundary_conditions", "correct_pressure_velocity_pairing", "check_mass_balance"),
    ),
    "turbulence_wall_treatment_mismatch": RootCause(
        "turbulence_wall_treatment_mismatch",
        "Wall treatment is inconsistent with the turbulence model or near-wall mesh",
        ("match_wall_functions", "check_y_plus", "regenerate_near_wall_mesh"),
    ),
    "linear_solver_stagnation": RootCause(
        "linear_solver_stagnation",
        "Linear-solver controls prevent residual reduction",
        ("adjust_solver_tolerances", "change_preconditioner", "inspect_matrix_conditioning"),
    ),
    "under_relaxation_instability": RootCause(
        "under_relaxation_instability",
        "Aggressive under-relaxation causes nonlinear oscillation",
        ("lower_relaxation_factors", "ramp_operating_conditions", "monitor_residual_trends"),
    ),
    "invalid_thermophysical_state": RootCause(
        "invalid_thermophysical_state",
        "The configured or evolved thermophysical state is non-physical",
        ("validate_material_properties", "bound_temperature_pressure", "check_units"),
    ),
    "steady_transient_mismatch": RootCause(
        "steady_transient_mismatch",
        "A steady formulation is used for an intrinsically unsteady case",
        ("switch_to_transient_solver", "estimate_physical_time_scale", "set_time_accurate_sampling"),
    ),
    "initialization_inconsistency": RootCause(
        "initialization_inconsistency",
        "Initial fields are incompatible with the configured physics or boundaries",
        ("reinitialize_fields", "validate_dimensions", "map_consistent_boundary_values"),
    ),
    "mass_imbalance": RootCause(
        "mass_imbalance",
        "Inlet and outlet treatment produces a persistent global mass imbalance",
        ("check_mass_balance", "audit_open_boundaries", "extend_domain_or_change_outlet"),
    ),
    "reference_pressure_missing": RootCause(
        "reference_pressure_missing",
        "An incompressible pressure system lacks a valid reference",
        ("set_pressure_reference", "check_closed_domain_constraints", "rerun_pressure_initialization"),
    ),
    "numerical_scheme_overshoot": RootCause(
        "numerical_scheme_overshoot",
        "An unbounded convection scheme creates non-physical field overshoots",
        ("use_bounded_scheme", "reduce_time_step", "inspect_gradient_quality"),
    ),
}


def known_codes() -> set[str]:
    return set(ROOT_CAUSES)

