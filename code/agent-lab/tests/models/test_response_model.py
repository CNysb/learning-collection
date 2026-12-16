import pytest
from pydantic import ValidationError

from agent_lab.models.response_model import AskResponse


def test_valid_response():
    assert AskResponse(answer="ok").answer == "ok"


def test_rejects_empty_answer():
    with pytest.raises(ValidationError):
        AskResponse(answer="")
