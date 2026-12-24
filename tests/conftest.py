"""Shared fixtures. No real LLM or network is used anywhere in the suite."""

from __future__ import annotations

import pytest

# A strong fake job-scam message that trips several red-flag rules.
SCAM_TEXT = (
    "Congratulations! You are SELECTED for a Work From Home Data Entry job. "
    "Limited seats, act now. To confirm, pay a refundable security deposit of Rs 1999. "
    "Share your Aadhaar and bank account to generate the offer letter. "
    "Contact us on WhatsApp only. Email: amzon.hr007@gmail.com, call 9876543210. "
    "Apply at careers-infotech.top/apply"
)

# A legitimate recruiting message that should trip no rules.
GENUINE_TEXT = (
    "Hi Ansh, thanks for applying to the Backend Intern role at Zoho. The next step "
    "is a technical interview on 5 Jan; our recruiter rekha.m@zohocorp.com will share "
    "a calendar invite. No payment is ever required. Details: careers.zoho.com"
)


@pytest.fixture
def scam_text() -> str:
    return SCAM_TEXT


@pytest.fixture
def genuine_text() -> str:
    return GENUINE_TEXT


@pytest.fixture
def fake_llm():
    """A scripted fake chat model for node/graph tests that need an LLM (M2+).

    Imported lazily so a version-specific import path can't break collection of
    tests that don't use it.
    """
    from langchain_core.language_models.fake_chat_models import FakeListChatModel

    return FakeListChatModel(responses=["ok"])
