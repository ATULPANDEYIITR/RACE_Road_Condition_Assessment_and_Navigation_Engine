"""Compatibility entry point for running RACE from a source checkout."""

from race.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
