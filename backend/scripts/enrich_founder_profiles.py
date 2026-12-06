import json

from pathlib import Path
from datetime import datetime, timezone


DATA_DIR = Path(__file__).resolve().parents[1] / "data"

FOUNDERS_FILE = DATA_DIR / "founders.json"
STARTUPS_FILE = DATA_DIR / "startups.json"
SOURCES_FILE = DATA_DIR / "sources.json"


SARVAM_SOURCE = "https://www.sarvam.ai/about-us"

ATOMICWORK_SOURCE = (
    "https://www.atomicwork.com/company/about"
)

CLUESO_SOURCE = "https://www.clueso.io/about"

CLUESO_YC_SOURCE = (
    "https://www.ycombinator.com/companies/clueso"
)


ENRICHMENT = {
    ("Sarvam AI", "Vivek Raghavan"): {
        "bio": (
            "Co-founder of Sarvam AI with experience "
            "in India's digital public infrastructure."
        ),
        "experience": [
            {
                "description": (
                    "Indian digital public infrastructure"
                )
            }
        ],
        "source_urls": [SARVAM_SOURCE],
    },

    ("Sarvam AI", "Pratyush Kumar"): {
        "bio": (
            "Co-founder of Sarvam AI with experience "
            "in open-source AI for Indian languages."
        ),
        "experience": [
            {
                "description": (
                    "Open-source AI for Indian languages"
                )
            }
        ],
        "source_urls": [SARVAM_SOURCE],
    },

    ("Atomicwork", "Vijay Rayapati"): {
        "role": "Co-founder & CEO",
        "bio": (
            "Co-founder and CEO of Atomicwork. "
            "Previously held a VP and GM role at Nutanix."
        ),
        "experience": [
            {
                "company": "Nutanix",
                "role": "VP and GM",
            }
        ],
        "source_urls": [ATOMICWORK_SOURCE],
    },

    ("Atomicwork", "Kiran Darisi"): {
        "role": "Co-founder & CTO",
        "bio": (
            "Co-founder and CTO of Atomicwork. "
            "Previously part of the Freshworks founding team."
        ),
        "experience": [
            {
                "company": "Freshworks",
                "role": "Founding team",
            }
        ],
        "source_urls": [ATOMICWORK_SOURCE],
    },

    ("Atomicwork", "Parsuram Vijayasankar"): {
        "role": "Co-founder & Chief Designer",
        "bio": (
            "Co-founder and design leader at Atomicwork. "
            "Previously part of the Freshworks founding team."
        ),
        "experience": [
            {
                "company": "Freshworks",
                "role": "Founding team",
            }
        ],
        "source_urls": [ATOMICWORK_SOURCE],
    },

    ("Clueso", "Akash Anand"): {
        "role": "Co-founder & CEO",
        "bio": (
            "Co-founder and CEO of Clueso, "
            "building AI-powered video products."
        ),
        "education": [
            {"institution": "IIT Madras"}
        ],
        "source_urls": [
            CLUESO_SOURCE,
            CLUESO_YC_SOURCE,
        ],
    },

    ("Clueso", "Neel Balar"): {
        "role": "Co-founder & CBO",
        "bio": (
            "Co-founder and CBO of Clueso with "
            "experience building consumer software."
        ),
        "education": [
            {
                "institution": "IIT Madras",
                "field": "Engineering Design and Data Science",
            }
        ],
        "source_urls": [
            CLUESO_SOURCE,
            CLUESO_YC_SOURCE,
        ],
    },

    ("Clueso", "Prajwal Prakash"): {
        "role": "Co-founder & CTO",
        "bio": (
            "Co-founder and CTO of Clueso with "
            "a computer science and AI background."
        ),
        "education": [
            {
                "institution": "IIT Madras",
                "field": "Computer Science",
                "graduation_year": 2022,
            }
        ],
        "experience": [
            {
                "company": "Adobe AI",
                "role": "Intern",
            },
            {
                "description": (
                    "Previously built Desklamp"
                )
            },
        ],
        "source_urls": [
            CLUESO_SOURCE,
            CLUESO_YC_SOURCE,
        ],
    },
}


def read_json(path):
    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def write_json(path, records):
    path.write_text(
        json.dumps(
            records,
            indent=2,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )


def merge_sources(existing, additional):
    return list(
        dict.fromkeys(existing + additional)
    )


def main():

    founders = read_json(FOUNDERS_FILE)
    startups = read_json(STARTUPS_FILE)
    sources = read_json(SOURCES_FILE)

    updated = 0

    for founder in founders:

        key = (
            founder["startup_name"],
            founder["full_name"],
        )

        enrichment = ENRICHMENT.get(key)

        if not enrichment:
            continue

        for field, value in enrichment.items():

            if field == "source_urls":
                founder[field] = merge_sources(
                    founder.get(field, []),
                    value,
                )
            else:
                founder[field] = value

        updated += 1

        print(
            "Enriched:",
            founder["full_name"],
        )

    startup_sources = {
        "Sarvam AI": [SARVAM_SOURCE],
        "Atomicwork": [ATOMICWORK_SOURCE],
        "Clueso": [
            CLUESO_SOURCE,
            CLUESO_YC_SOURCE,
        ],
    }

    for startup in startups:

        additional = startup_sources.get(
            startup["name"],
            [],
        )

        startup["source_urls"] = merge_sources(
            startup.get("source_urls", []),
            additional,
        )

    source_details = [
        (
            "Sarvam AI Official About Page",
            SARVAM_SOURCE,
            "official_website",
        ),
        (
            "Atomicwork Official About Page",
            ATOMICWORK_SOURCE,
            "official_website",
        ),
        (
            "Clueso Official About Page",
            CLUESO_SOURCE,
            "official_website",
        ),
        (
            "Clueso Y Combinator Profile",
            CLUESO_YC_SOURCE,
            "startup_directory",
        ),
    ]

    existing_urls = {
        source["url"]
        for source in sources
    }

    for name, url, source_type in source_details:

        if url in existing_urls:
            continue

        sources.append({
            "name": name,
            "url": url,
            "source_type": source_type,
            "accessed_at": datetime.now(
                timezone.utc
            ).date().isoformat(),
            "fields": [
                "founder_name",
                "role",
                "education",
                "experience",
                "bio",
            ],
            "collection_method": (
                "Public source review"
            ),
        })

        existing_urls.add(url)

    write_json(FOUNDERS_FILE, founders)
    write_json(STARTUPS_FILE, startups)
    write_json(SOURCES_FILE, sources)

    print("\nENRICHMENT SUMMARY")
    print("Founder profiles enriched:", updated)
    print("Total founders:", len(founders))
    print("Total startups:", len(startups))
    print("Total registered sources:", len(sources))


if __name__ == "__main__":
    main()