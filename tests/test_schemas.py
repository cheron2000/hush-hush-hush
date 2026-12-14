import pytest
from pydantic import ValidationError

from app.api.schemas import ProjectRequest


def test_valid_project_request():
    request = ProjectRequest(prompt="A king discovers a betrayal.")
    assert request.duration_seconds == 15
    assert request.visual_style == "roblox"


def test_short_prompt_rejected():
    with pytest.raises(ValidationError):
        ProjectRequest(prompt="short")


def test_duration_out_of_range_rejected():
    with pytest.raises(ValidationError):
        ProjectRequest(prompt="A sufficiently long story prompt.", duration_seconds=300)
