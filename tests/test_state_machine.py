import pytest

from app.core.state_machine import JobState, transition


def test_valid_transition():
    assert transition(JobState.QUEUED, JobState.SCRIPTING) == JobState.SCRIPTING


def test_invalid_transition_rejected():
    with pytest.raises(ValueError):
        transition(JobState.QUEUED, JobState.COMPLETED)
