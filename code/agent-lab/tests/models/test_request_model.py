import pytest
from pydantic import ValidationError

from agent_lab.models.request_model import AskRequest


def test_valid_request():
    req = AskRequest(question="hi")
    assert req.question == "hi"


def test_strips_whitespace():
    assert AskRequest(question="   hi   ").question == "hi"


@pytest.mark.parametrize("q", ["", "   "])
def test_rejects_blank(q):
    with pytest.raises(ValidationError):
        AskRequest(question=q)


def test_rejects_too_long():
    with pytest.raises(ValidationError):
        AskRequest(question="a" * 201)


def test_rejects_missing():
    with pytest.raises(ValidationError):
        AskRequest()  # type: ignore[call-arg]
