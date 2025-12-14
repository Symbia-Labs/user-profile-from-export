import argparse
from pathlib import Path

from .synthesize import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Offline interaction profile derivation from OpenAI export")
    parser.add_argument("--input", required=True, help="Path to OpenAI export zip or directory")
    parser.add_argument("--files", help="Path to files export zip or directory", default=None)
    parser.add_argument("--output", required=True, help="Output directory for user.json and profile_report.md")
    args = parser.parse_args()

    run_pipeline(Path(args.input), Path(args.files) if args.files else None, Path(args.output))


if __name__ == "__main__":
    main()
