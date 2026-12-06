import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "data"

AIBOOMI_SOURCE = (
    "https://aiboomi.org/blogs/"
    "introducing-anchor-30-indias-ai-native-companies-at-scale/"
)

SARVAM_SOURCE = "https://www.sarvam.ai/about-us"


companies = [
    (
        "Sarvam AI",
        ["Vivek Raghavan", "Pratyush Kumar"],
        SARVAM_SOURCE,
    ),
    (
        "Composio",
        ["Soham Ganatra", "Karan Vaidya"],
        AIBOOMI_SOURCE,
    ),
    (
        "Atomicwork",
        [
            "Vijay Rayapati",
            "Kiran Darisi",
            "Parsuram Vijayasankar",
        ],
        AIBOOMI_SOURCE,
    ),
    (
        "Clueso",
        ["Akash Anand", "Prajwal Prakash", "Neel Balar"],
        AIBOOMI_SOURCE,
    ),
    (
        "Arintra",
        ["Nitesh Shroff", "Preeti Bhargava"],
        AIBOOMI_SOURCE,
    ),
    (
        "Dashverse",
        [
            "Sanidhya Narain",
            "Lalith Gudipati",
            "Soumyadeep Mukherjee",
        ],
        AIBOOMI_SOURCE,
    ),
]


founders = []

for startup_name, names, source in companies:
    for name in names:
        founders.append(
            {
                "startup_name": startup_name,
                "full_name": name,
                "role": "Co-founder",
                "location": "",
                "bio": f"Co-founder of {startup_name}.",
                "education": [],
                "experience": [],
                "skills": [],
                "interests": [],
                "linkedin_url": "",
                "professional_url": "",
                "email": None,
                "email_status": "unknown",
                "email_confidence": 0.0,
                "email_source": "",
                "source_urls": [source],
            }
        )


with open(
    DATA_DIR / "founders.json",
    "w",
    encoding="utf-8",
) as file:
    json.dump(
        founders,
        file,
        indent=2,
        ensure_ascii=False,
    )


print(f"Startups covered: {len(companies)}")
print(f"Founder records created: {len(founders)}")
print("Founder dataset generated successfully")