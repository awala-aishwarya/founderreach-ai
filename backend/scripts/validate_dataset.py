from app.services.data_validation import validate_local_dataset


def main():
    result = validate_local_dataset()

    print("=" * 50)
    print("FOUNDERREACH AI - DATASET VALIDATION")
    print("=" * 50)

    print(f"Startups: {result['startup_count']}")
    print(f"Founders: {result['founder_count']}")
    print(f"Sources: {result['source_count']}")
    print(f"Errors: {len(result['errors'])}")
    print(f"Warnings: {len(result['warnings'])}")

    if result["errors"]:
        print("\nVALIDATION ERRORS:")

        for error in result["errors"]:
            print(f" - {error}")

    if result["warnings"]:
        print("\nDATA WARNINGS:")

        for warning in result["warnings"]:
            print(f" - {warning}")

    if result["valid"]:
        print("\nDATASET VALIDATION PASSED")
    else:
        print("\nDATASET VALIDATION FAILED")
        raise SystemExit(1)


if __name__ == "__main__":
    main()