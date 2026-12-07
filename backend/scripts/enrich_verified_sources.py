import json
from pathlib import Path
from datetime import datetime, timezone


DATA_DIR = Path(__file__).resolve().parents[1] / "data"

COMPOSIO_SOURCE = "https://lsip.com/company/composio/"
KARAN_SOURCE = "https://www.kvaidya.com/"
DASHVERSE_SOURCE = "https://www.z47.com/portfolio/dashverse"
DASHVERSE_FUNDING = (
    "https://z47.com/news/"
    "z47-backed-dashverse-raises-13m-series-a-to-unlock-"
    "the-next-wave-of-ai-native-entertainment"
)


def load(filename):
    return json.loads(
        (DATA_DIR / filename).read_text(
            encoding="utf-8-sig"
        )
    )


def save(filename, records):
    (DATA_DIR / filename).write_text(
        json.dumps(
            records,
            indent=2,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )


def add_sources(record, *urls):
    record["source_urls"] = list(
        dict.fromkeys(
            record.get("source_urls", []) + list(urls)
        )
    )


def main():

    startups = load("startups.json")
    founders = load("founders.json")
    sources = load("sources.json")

    now = datetime.now(timezone.utc)

    new_sources = [
        {
            "name": "Lightspeed Composio Portfolio",
            "url": COMPOSIO_SOURCE,
            "source_type": "investor_portfolio",
            "fields": [
                "founder_names",
                "founding_year",
                "funding_stage",
                "company_description",
            ],
        },
        {
            "name": "Karan Vaidya Professional Website",
            "url": KARAN_SOURCE,
            "source_type": "founder_website",
            "fields": [
                "founder_name",
                "role",
                "education",
                "experience",
                "professional_url",
                "published_professional_contact",
            ],
        },
        {
            "name": "Z47 Dashverse Portfolio",
            "url": DASHVERSE_SOURCE,
            "source_type": "investor_portfolio",
            "fields": [
                "founder_names",
                "company_description",
            ],
        },
        {
            "name": "Z47 Dashverse Funding Announcement",
            "url": DASHVERSE_FUNDING,
            "source_type": "investor_announcement",
            "fields": [
                "founder_names",
                "founding_year",
                "operating_locations",
                "funding_stage",
                "company_description",
            ],
        },
    ]

    existing_urls = {
        source["url"] for source in sources
    }

    added_sources = 0

    for source in new_sources:

        if source["url"] not in existing_urls:

            source["accessed_at"] = now.date().isoformat()
            source["collection_method"] = (
                "Public source review with AI-assisted research"
            )

            sources.append(source)
            existing_urls.add(source["url"])
            added_sources += 1

    updated_startups = 0

    for startup in startups:

        if startup["name"] == "Composio":

            startup["founded_year"] = 2023
            startup["funding_stage"] = "Series A"

            add_sources(startup, COMPOSIO_SOURCE)

            updated_startups += 1

        elif startup["name"] == "Dashverse":

            startup["funding_stage"] = "Series A"

            startup["description"] = (
                "Builds AI-powered tools and platforms "
                "for digital comics, generative video "
                "and mobile-first storytelling."
            )

            add_sources(
                startup,
                DASHVERSE_SOURCE,
                DASHVERSE_FUNDING,
            )

            updated_startups += 1

    updated_founders = 0

    for founder in founders:

        name = founder["full_name"]
        company = founder["startup_name"]

        if company == "Composio":

            add_sources(founder, COMPOSIO_SOURCE)

            if name == "Karan Vaidya":

                founder["role"] = "Co-founder & CTO"

                founder["bio"] = (
                    "Co-founder and CTO of Composio, "
                    "with an IIT Bombay background and "
                    "previous experience at Google and Rubrik."
                )

                founder["education"] = [
                    {"description": "IIT Bombay"}
                ]

                founder["experience"] = [
                    {"description": "Google"},
                    {"description": "Rubrik"},
                ]

                founder["professional_url"] = KARAN_SOURCE

                add_sources(founder, KARAN_SOURCE)

            updated_founders += 1

        elif company == "Dashverse":

            add_sources(
                founder,
                DASHVERSE_SOURCE,
                DASHVERSE_FUNDING,
            )

            updated_founders += 1

    save("startups.json", startups)
    save("founders.json", founders)
    save("sources.json", sources)

    print("Dataset enrichment completed")
    print("Startups updated:", updated_startups)
    print("Founders updated:", updated_founders)
    print("New sources added:", added_sources)

    print("\nFINAL DATASET")
    print("Startups:", len(startups))
    print("Founders:", len(founders))
    print("Sources:", len(sources))


if __name__ == "__main__":
    main()