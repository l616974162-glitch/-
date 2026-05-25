from __future__ import annotations

import sys

from .diagnostics import collect_checks, format_checks


USAGE = "用法：python -m screen_translator doctor"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args == ["doctor"]:
        print(format_checks(collect_checks()))
        return 0
    print(USAGE)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
