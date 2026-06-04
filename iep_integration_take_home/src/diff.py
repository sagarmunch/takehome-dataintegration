"""Diff engine: compare previous vs current canonical records."""

from dataclasses import asdict
from .models import Student, Goal


def _compare_fields(prev, curr, fields: list[str]) -> list[str]:
    """Return list of fields that differ between two dataclass instances."""
    changed = []
    pd = asdict(prev)
    cd = asdict(curr)
    for f in fields:
        if pd.get(f) != cd.get(f):
            changed.append(f)
    return changed


STUDENT_COMPARE_FIELDS = [
    "first_name", "last_name", "dob", "grade_level", "school_name",
    "iep_status", "primary_disability", "case_manager_name",
    "case_manager_email", "accommodations", "record_status",
]

GOAL_COMPARE_FIELDS = [
    "goal_area", "goal_text", "baseline", "start_date", "end_date",
    "measurement_method", "goal_status",
]


def diff_records(previous: list, current: list, compare_fields: list[str],
                 rejected_ids: set[str] | None = None,
                 rejected_owner_ids: set[str] | None = None) -> dict:
    """Compare previous vs current records by source_id.

    Args:
        previous: List of records from previous snapshot.
        current: List of valid records from current snapshot.
        compare_fields: Fields to compare for change detection.
        rejected_ids: Source IDs that were present in the current file but
            rejected during validation. These should NOT be counted as
            "disappeared" — the record is still in the export, just invalid.
        rejected_owner_ids: Student source IDs whose records were rejected.
            Any previous record whose student_source_id is in this set will
            be suppressed from inactivation. This handles the case where a
            student's corruption makes it impossible to reconstruct their
            goal IDs from current data.

    Returns:
        {
            "created": [record, ...],
            "updated": [(record, changed_fields), ...],
            "inactivated": [source_id, ...],
        }
    """
    prev_map = {r.source_id: r for r in previous}
    curr_map = {r.source_id: r for r in current}
    rejected_ids = rejected_ids or set()
    rejected_owner_ids = rejected_owner_ids or set()

    created = []
    updated = []
    inactivated = []

    for sid, rec in curr_map.items():
        if sid not in prev_map:
            created.append(rec)
        else:
            changed = _compare_fields(prev_map[sid], rec, compare_fields)
            if changed:
                updated.append((rec, changed))

    for sid, rec in prev_map.items():
        if sid not in curr_map and sid not in rejected_ids:
            # If the record has a student_source_id and that student was
            # rejected, suppress inactivation — we can't know whether the
            # goal is truly gone or just unreadable due to student corruption
            owner_id = getattr(rec, "student_source_id", None)
            if owner_id and owner_id in rejected_owner_ids:
                continue
            inactivated.append(sid)

    return {
        "created": created,
        "updated": updated,
        "inactivated": inactivated,
    }
