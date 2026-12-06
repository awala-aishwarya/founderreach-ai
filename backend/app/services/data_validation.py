import json
from pathlib import Path
from urllib.parse import urlparse


DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_json(filename: str) -> list:
    path = DATA_DIR / filename

    with path.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(f"{filename} must contain a JSON list")

    if not all(isinstance(item, dict) for item in data):
        raise ValueError(f"{filename} must contain JSON objects")

    return data


def normalize(value: str) -> str:
    return " ".join(value.strip().lower().split())


def valid_url(value: str) -> bool:
    if not isinstance(value, str):
        return False

    try:
        parsed = urlparse(value)

        return (
            parsed.scheme in {"http", "https"}
            and bool(parsed.hostname)
        )

    except ValueError:
        return False


def validate_dataset(startups, founders, sources):
    errors = []
    warnings = []

    startup_names = set()
    founder_keys = set()
    source_urls = set()

    for source in sources:
        url = source.get("url", "")

        if not valid_url(url):
            errors.append(f"Invalid source URL: {url}")
        else:
            source_urls.add(url)

    for startup in startups:
        name = startup.get("name", "")
        key = normalize(name)

        if not key:
            errors.append("Startup name is missing")
            continue

        if key in startup_names:
            errors.append(f"Duplicate startup: {name}")

        startup_names.add(key)

        for field in [
            "website",
            "domain",
            "description",
            "industry",
            "country",
        ]:
            if not startup.get(field):
                errors.append(f"{name}: missing {field}")

        if not valid_url(startup.get("website", "")):
            errors.append(f"{name}: invalid website URL")

        urls = startup.get("source_urls", [])

        if not urls:
            errors.append(f"{name}: missing sources")

        for url in urls:
            if not valid_url(url):
                errors.append(f"{name}: invalid source URL")

            elif url not in source_urls:
                errors.append(f"{name}: unregistered source {url}")

    for founder in founders:
        name = founder.get("full_name", "")
        startup_name = founder.get("startup_name", "")

        if not normalize(name):
            errors.append("Founder name is missing")

        if normalize(startup_name) not in startup_names:
            errors.append(
                f"{name}: startup not found: {startup_name}"
            )

        key = (
            normalize(startup_name),
            normalize(name),
        )

        if key in founder_keys:
            errors.append(f"Duplicate founder: {name}")

        founder_keys.add(key)

        if not founder.get("role"):
            errors.append(f"{name}: missing role")

        urls = founder.get("source_urls", [])

        if not urls:
            errors.append(f"{name}: missing sources")

        for url in urls:
            if not valid_url(url):
                errors.append(f"{name}: invalid source URL")

            elif url not in source_urls:
                errors.append(f"{name}: unregistered source {url}")

        email = founder.get("email")
        confidence = founder.get("email_confidence", 0)
        status = founder.get("email_status", "unknown")

        if not isinstance(confidence, (int, float)):
            errors.append(f"{name}: invalid email confidence")

        elif not 0 <= confidence <= 1:
            errors.append(f"{name}: confidence outside 0-1")

        if email and not founder.get("email_source"):
            errors.append(f"{name}: email has no evidence")

        if not email:
            if status != "unknown" or confidence != 0:
                errors.append(
                    f"{name}: inconsistent missing email status"
                )

            warnings.append(
                f"{name}: professional email not available"
            )

    return {
        "valid": len(errors) == 0,
        "startup_count": len(startups),
        "founder_count": len(founders),
        "source_count": len(sources),
        "errors": errors,
        "warnings": warnings,
    }


def validate_local_dataset():
    return validate_dataset(
        load_json("startups.json"),
        load_json("founders.json"),
        load_json("sources.json"),
    )