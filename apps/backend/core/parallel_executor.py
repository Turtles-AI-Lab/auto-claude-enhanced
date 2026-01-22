"""
Parallel Subtask Executor
=========================

Executes multiple subtasks in parallel using multiple Claude Code agents.
Respects both phase dependencies and subtask-level dependencies.
"""

import json
from pathlib import Path
from typing import Any


def get_available_subtasks(spec_dir: Path, max_parallel: int = 3) -> list[dict[str, Any]]:
    """
    Get multiple subtasks that can be executed in parallel.

    Respects:
    - Phase dependencies (phases must complete in order)
    - Subtask dependencies (subtasks with depends_on field)
    - Max parallel limit (default: 3 concurrent agents)

    Args:
        spec_dir: Directory containing implementation_plan.json
        max_parallel: Maximum number of subtasks to return (default: 3)

    Returns:
        List of subtask dicts that can be run in parallel
    """
    plan_file = spec_dir / "implementation_plan.json"

    if not plan_file.exists():
        return []

    try:
        with open(plan_file, encoding="utf-8") as f:
            plan = json.load(f)

        phases = plan.get("phases", [])

        # Build phase completion map
        phase_complete: dict[str, bool] = {}
        for i, phase in enumerate(phases):
            phase_id_value = phase.get("id")
            phase_id_raw = phase_id_value if phase_id_value is not None else phase.get("phase")
            phase_id_key = str(phase_id_raw) if phase_id_raw is not None else f"unknown:{i}"
            subtasks = phase.get("subtasks", phase.get("chunks", []))
            phase_complete[phase_id_key] = all(
                s.get("status") == "completed" for s in subtasks
            )

        # Build subtask completion map (across ALL phases)
        subtask_complete: dict[str, bool] = {}
        subtask_in_progress: dict[str, bool] = {}
        for phase in phases:
            for subtask in phase.get("subtasks", phase.get("chunks", [])):
                st_id = str(subtask.get("id", ""))
                status = subtask.get("status", "pending")
                subtask_complete[st_id] = status == "completed"
                subtask_in_progress[st_id] = status == "in_progress"

        # Find all available subtasks
        available_subtasks: list[dict[str, Any]] = []

        for phase in phases:
            # Check phase dependencies
            phase_id_value = phase.get("id")
            phase_id = phase_id_value if phase_id_value is not None else phase.get("phase")
            depends_on_raw = phase.get("depends_on", [])

            if isinstance(depends_on_raw, list):
                depends_on = [str(d) for d in depends_on_raw if d is not None]
            elif depends_on_raw is None:
                depends_on = []
            else:
                depends_on = [str(depends_on_raw)]

            # Skip if phase dependencies not satisfied
            deps_satisfied = all(phase_complete.get(dep, False) for dep in depends_on)
            if not deps_satisfied:
                continue

            # Check each subtask in this phase
            for subtask in phase.get("subtasks", phase.get("chunks", [])):
                status = subtask.get("status", "pending")

                # Skip if not pending
                if status not in {"pending", "not_started", "not started"}:
                    continue

                # Check subtask-level dependencies
                subtask_depends_on = subtask.get("depends_on", [])
                if isinstance(subtask_depends_on, str):
                    subtask_depends_on = [subtask_depends_on]
                elif not isinstance(subtask_depends_on, list):
                    subtask_depends_on = []

                # Check if all subtask dependencies are completed
                subtask_deps_satisfied = all(
                    subtask_complete.get(dep_id, False)
                    for dep_id in subtask_depends_on
                )

                if not subtask_deps_satisfied:
                    continue

                # This subtask is available!
                available_subtasks.append({
                    **subtask,
                    "status": "pending",
                    "phase_id": phase_id,
                    "phase_name": phase.get("name"),
                    "phase_num": phase.get("phase"),
                })

                # Stop if we've reached max_parallel
                if len(available_subtasks) >= max_parallel:
                    return available_subtasks

        return available_subtasks

    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return []


def mark_subtask_in_progress(spec_dir: Path, subtask_id: str) -> bool:
    """
    Mark a subtask as in_progress in the implementation plan.

    Args:
        spec_dir: Directory containing implementation_plan.json
        subtask_id: ID of the subtask to mark

    Returns:
        True if successful, False otherwise
    """
    plan_file = spec_dir / "implementation_plan.json"

    if not plan_file.exists():
        return False

    try:
        with open(plan_file, encoding="utf-8") as f:
            plan = json.load(f)

        # Find and update the subtask
        for phase in plan.get("phases", []):
            for subtask in phase.get("subtasks", phase.get("chunks", [])):
                if str(subtask.get("id")) == str(subtask_id):
                    subtask["status"] = "in_progress"

                    # Write back
                    with open(plan_file, "w", encoding="utf-8") as f:
                        json.dump(plan, f, indent=2, ensure_ascii=False)
                    return True

        return False

    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return False


def mark_subtask_completed(spec_dir: Path, subtask_id: str) -> bool:
    """
    Mark a subtask as completed in the implementation plan.

    Args:
        spec_dir: Directory containing implementation_plan.json
        subtask_id: ID of the subtask to mark

    Returns:
        True if successful, False otherwise
    """
    plan_file = spec_dir / "implementation_plan.json"

    if not plan_file.exists():
        return False

    try:
        with open(plan_file, encoding="utf-8") as f:
            plan = json.load(f)

        # Find and update the subtask
        for phase in plan.get("phases", []):
            for subtask in phase.get("subtasks", phase.get("chunks", [])):
                if str(subtask.get("id")) == str(subtask_id):
                    subtask["status"] = "completed"

                    # Write back
                    with open(plan_file, "w", encoding="utf-8") as f:
                        json.dump(plan, f, indent=2, ensure_ascii=False)
                    return True

        return False

    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return False


def mark_subtask_failed(spec_dir: Path, subtask_id: str) -> bool:
    """
    Mark a subtask as failed in the implementation plan.

    Args:
        spec_dir: Directory containing implementation_plan.json
        subtask_id: ID of the subtask to mark

    Returns:
        True if successful, False otherwise
    """
    plan_file = spec_dir / "implementation_plan.json"

    if not plan_file.exists():
        return False

    try:
        with open(plan_file, encoding="utf-8") as f:
            plan = json.load(f)

        # Find and update the subtask
        for phase in plan.get("phases", []):
            for subtask in phase.get("subtasks", phase.get("chunks", [])):
                if str(subtask.get("id")) == str(subtask_id):
                    subtask["status"] = "failed"

                    # Write back
                    with open(plan_file, "w", encoding="utf-8") as f:
                        json.dump(plan, f, indent=2, ensure_ascii=False)
                    return True

        return False

    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return False
