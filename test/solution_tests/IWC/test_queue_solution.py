from __future__ import annotations

from solutions.IWC.queue_solution_entrypoint import QueueSolutionEntrypoint
from solutions.IWC.task_types import TaskSubmission

from .utils import (
    call_age,
    call_dequeue,
    call_enqueue,
    call_purge,
    call_size,
    iso_ts,
    run_queue,
)

# Timestamps copied from challenges/IWC_R1.txt so tests track the published examples.
_TS_R1 = "2025-10-20 12:00:00"
_TS_NEWER = "2025-10-20 12:05:00"
_TS_OLDER = "2025-10-20 12:00:00"


def test_enqueue_size_dequeue_flow() -> None:
    run_queue([
        call_enqueue("companies_house", 1, iso_ts(delta_minutes=0)).expect(1),
        call_size().expect(1),
        call_dequeue().expect("companies_house", 1),
    ])


def test_iwc_r1_example_rule_of_three() -> None:
    """IWC_R1 Example #1 — user with 3+ tasks is prioritised ahead of others."""
    run_queue([
        call_enqueue("companies_house", 1, _TS_R1).expect(1),
        call_enqueue("bank_statements", 2, _TS_R1).expect(2),
        call_enqueue("id_verification", 1, _TS_R1).expect(3),
        call_enqueue("bank_statements", 1, _TS_R1).expect(4),
        call_dequeue().expect("companies_house", 1),
        call_dequeue().expect("id_verification", 1),
        call_dequeue().expect("bank_statements", 1),
        call_dequeue().expect("bank_statements", 2),
    ])


def test_iwc_r1_example_timestamp_ordering() -> None:
    """IWC_R1 Example #2 — older timestamp dequeues first when competing."""
    run_queue([
        call_enqueue("bank_statements", 1, _TS_NEWER).expect(1),
        call_enqueue("bank_statements", 2, _TS_OLDER).expect(2),
        call_dequeue().expect("bank_statements", 2),
        call_dequeue().expect("bank_statements", 1),
    ])


def test_iwc_r1_example_dependency_resolution() -> None:
    """IWC_R1 Example #3 — credit_check pulls in companies_house first."""
    run_queue([
        call_enqueue("credit_check", 1, _TS_R1).expect(2),
        call_dequeue().expect("companies_house", 1),
        call_dequeue().expect("credit_check", 1),
    ])


def test_dequeue_empty_returns_none() -> None:
    assert QueueSolutionEntrypoint().dequeue() is None


def test_age_is_zero_for_legacy_stub() -> None:
    assert QueueSolutionEntrypoint().age() == 0


def test_purge_clears_queue() -> None:
    """Same entrypoint instance: purge returns True and leaves nothing to dequeue."""
    q = QueueSolutionEntrypoint()
    n = q.enqueue(
        TaskSubmission(provider="companies_house", user_id=1, timestamp=iso_ts(delta_minutes=0)),
    )
    assert n == 1
    assert q.purge() is True
    assert q.size() == 0
    assert q.dequeue() is None


def test_run_queue_age_and_purge_helpers() -> None:
    run_queue([
        call_enqueue("companies_house", 1, iso_ts(delta_minutes=0)).expect(1),
        call_age().expect(0),
        call_purge().expect(True),
        call_size().expect(0),
    ])

