from copy import deepcopy

from app.services.data_validation import (
    load_json,
    validate_dataset,
    validate_local_dataset,
)


def get_dataset():
    return (
        load_json("startups.json"),
        load_json("founders.json"),
        load_json("sources.json"),
    )


def test_dataset_is_valid():
    result = validate_local_dataset()

    assert result["valid"] is True
    assert result["errors"] == []


def test_dataset_is_not_empty():
    startups, founders, sources = get_dataset()

    assert len(startups) > 0
    assert len(founders) > 0
    assert len(sources) > 0


def test_duplicate_startup_rejected():
    startups, founders, sources = get_dataset()

    startups.append(deepcopy(startups[0]))

    result = validate_dataset(
        startups, founders, sources
    )

    assert result["valid"] is False
    assert any(
        "Duplicate startup" in error
        for error in result["errors"]
    )


def test_duplicate_founder_rejected():
    startups, founders, sources = get_dataset()

    founders.append(deepcopy(founders[0]))

    result = validate_dataset(
        startups, founders, sources
    )

    assert result["valid"] is False
    assert any(
        "Duplicate founder" in error
        for error in result["errors"]
    )


def test_unknown_startup_rejected():
    startups, founders, sources = get_dataset()

    founders[0]["startup_name"] = "Nonexistent Startup"

    result = validate_dataset(
        startups, founders, sources
    )

    assert result["valid"] is False


def test_missing_source_rejected():
    startups, founders, sources = get_dataset()

    startups[0]["source_urls"] = []

    result = validate_dataset(
        startups, founders, sources
    )

    assert result["valid"] is False


def test_invalid_email_confidence_rejected():
    startups, founders, sources = get_dataset()

    founders[0]["email_confidence"] = 1.5

    result = validate_dataset(
        startups, founders, sources
    )

    assert result["valid"] is False


def test_email_without_evidence_rejected():
    startups, founders, sources = get_dataset()

    founders[0]["email"] = "test@example.com"
    founders[0]["email_source"] = ""

    result = validate_dataset(
        startups, founders, sources
    )

    assert result["valid"] is False


def test_invalid_website_rejected():
    startups, founders, sources = get_dataset()

    startups[0]["website"] = "invalid-url"

    result = validate_dataset(
        startups, founders, sources
    )

    assert result["valid"] is False