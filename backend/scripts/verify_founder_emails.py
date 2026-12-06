import argparse
from collections import Counter
from datetime import datetime

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.founder import Founder
from app.models.startup import Startup

from app.services.email_discovery import (
    load_email_evidence,
    validate_evidence_record,
    discover_founder_email,
)


def main():

    parser = argparse.ArgumentParser(
        description="Verify source-backed founder emails"
    )

    parser.add_argument(
        "--skip-dns",
        action="store_true",
        help="Skip live DNS and MX lookups",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview results without updating database",
    )

    args = parser.parse_args()

    records = load_email_evidence()

    print("=" * 55)
    print("FOUNDERREACH AI - EMAIL VERIFICATION")
    print("=" * 55)

    print("Evidence records:", len(records))
    print("DNS verification:", not args.skip_dns)
    print("Dry run:", args.dry_run)

    validation_errors = []

    for index, record in enumerate(records, start=1):

        errors = validate_evidence_record(record)

        for error in errors:
            validation_errors.append(
                f"Record {index}: {error}"
            )

    if validation_errors:

        print("\nEVIDENCE VALIDATION FAILED")

        for error in validation_errors:
            print("-", error)

        return 1

    db = SessionLocal()

    counts = Counter()
    processed = 0

    try:

        rows = db.execute(
            select(Founder, Startup)
            .join(
                Startup,
                Founder.startup_id == Startup.id,
            )
            .order_by(Founder.id)
        ).all()

        for founder, startup in rows:

            result = discover_founder_email(
                founder_name=founder.full_name,
                startup_name=startup.name,
                company_domain=startup.domain,
                records=records,
                perform_dns=not args.skip_dns,
            )

            counts[result["status"]] += 1
            processed += 1

            print(
                f"\n{founder.full_name}"
                f" | {startup.name}"
            )

            print("Status:", result["status"])
            print("Confidence:", result["confidence"])
            print("Evidence:", result["evidence_count"])
            print(
                "Mailbox verified:",
                result["mailbox_verified"],
            )

            if args.dry_run:
                continue

            if result["status"] in {
                "published",
                "domain_validated",
            }:

                founder.email = result["email"]

                founder.email_status = (
                    result["status"]
                )

                founder.email_confidence = (
                    result["confidence"]
                )

                founder.email_source = (
                    result["source_url"]
                )

            else:

                founder.email = None
                founder.email_status = result["status"]
                founder.email_confidence = 0.0
                founder.email_source = ""

            founder.email_checked_at = (
                datetime.fromisoformat(
                    result["checked_at"]
                )
            )

        if args.dry_run:
            db.rollback()
        else:
            db.commit()

        print("\n" + "=" * 55)
        print("VERIFICATION SUMMARY")
        print("=" * 55)

        print("Founders processed:", processed)

        for status in [
            "published",
            "domain_validated",
            "unverified",
            "invalid",
            "generic_contact",
            "unknown",
        ]:

            print(
                f"{status}:",
                counts[status],
            )

        supported = (
            counts["published"]
            + counts["domain_validated"]
        )

        coverage = (
            round(supported / processed * 100, 2)
            if processed
            else 0.0
        )

        print(
            "Source-backed founder emails:",
            supported,
        )

        print(
            "Email coverage:",
            f"{coverage}%",
        )

        print(
            "Individual mailboxes verified: 0"
        )

        if args.dry_run:
            print("No database changes made.")
        else:
            print("Database updated successfully.")

        return 0

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


if __name__ == "__main__":
    raise SystemExit(main())