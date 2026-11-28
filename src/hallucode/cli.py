"""Argument parsing only: one subcommand per invocation, no scientific logic."""

from __future__ import annotations

import argparse
import sys

from hallucode.application import COMMANDS, build_options, execute
from hallucode.config.load import ConfigError, load_config

EXIT_OK = 0
EXIT_FAILURE = 1
EXIT_INVALID = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hallucode",
        description="Generate, judge, train, detect, analyse and revise generated code.",
    )
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")
    for command in COMMANDS:
        sub = subparsers.add_parser(command, help=f"run the {command} activity")
        sub.add_argument("--config", required=True, help="activity YAML (extends base.yaml)")
        sub.add_argument("--model", action="append", default=[], metavar="ID",
                         help="select a configured model id (repeatable)")
        sub.add_argument("--limit", type=int, default=None, metavar="N",
                         help="limit the number of units processed")
        sub.add_argument("--retry", action="store_true", help="retry previously failed rows")
        sub.add_argument("--no-ui", action="store_true", help="plain log lines, no Rich panel")
        sub.add_argument("--log-level", default=None,
                         choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return EXIT_INVALID
    try:
        config = load_config(args.config)
        options = build_options(
            args.command,
            config,
            model=tuple(args.model),
            limit=args.limit,
            retry=args.retry,
            no_ui=args.no_ui,
            log_level=args.log_level,
        )
        return execute(options)
    except ConfigError as exc:
        print(f"configuration error: {exc}", file=sys.stderr)
        return EXIT_INVALID
    except KeyboardInterrupt:
        return 130
    except FileNotFoundError as exc:
        print(f"missing input: {exc}", file=sys.stderr)
        return EXIT_INVALID
    except Exception as exc:  # noqa: BLE001 - CLI boundary: any failure is operational, never success
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return EXIT_FAILURE


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
