from sqlalchemy import select, func

from app.core.database import SessionLocal, init_db
from app.models.startup import Startup
from app.models.founder import Founder

from app.services.data_validation import (
    load_json,
    validate_local_dataset,
    normalize,
)


def seed_database():
    validation = validate_local_dataset()

    if not validation["valid"]:
        for error in validation["errors"]:
            print(error)

        raise SystemExit("Dataset validation failed")

    init_db()

    startups = load_json("startups.json")
    founders = load_json("founders.json")

    db = SessionLocal()

    startup_created = 0
    startup_updated = 0
    founder_created = 0
    founder_updated = 0

    try:
        startup_map = {
            normalize(item.name): item
            for item in db.scalars(select(Startup)).all()
        }

        for record in startups:
            key = normalize(record["name"])
            startup = startup_map.get(key)

            if startup is None:
                startup = Startup(**record)
                db.add(startup)
                db.flush()

                startup_map[key] = startup
                startup_created += 1

            else:
                for field, value in record.items():
                    setattr(startup, field, value)

                startup_updated += 1

        db.flush()

        founder_map = {
            (item.startup_id, normalize(item.full_name)): item
            for item in db.scalars(select(Founder)).all()
        }

        for record in founders:
            payload = dict(record)

            startup_name = payload.pop("startup_name")
            startup = startup_map[normalize(startup_name)]

            key = (
                startup.id,
                normalize(payload["full_name"]),
            )

            founder = founder_map.get(key)

            if founder is None:
                founder = Founder(
                    startup_id=startup.id,
                    **payload,
                )

                db.add(founder)
                founder_map[key] = founder
                founder_created += 1

            else:
                for field, value in payload.items():
                    setattr(founder, field, value)

                founder_updated += 1

        db.commit()

        total_startups = db.scalar(
            select(func.count()).select_from(Startup)
        )

        total_founders = db.scalar(
            select(func.count()).select_from(Founder)
        )

        print("=" * 50)
        print("FOUNDERREACH AI - DATABASE INGESTION")
        print("=" * 50)

        print(f"Startups created: {startup_created}")
        print(f"Startups updated: {startup_updated}")
        print(f"Founders created: {founder_created}")
        print(f"Founders updated: {founder_updated}")

        print("\nDATABASE TOTALS")
        print(f"Startups: {total_startups}")
        print(f"Founders: {total_founders}")

        print("\nDATABASE INGESTION SUCCESSFUL")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()