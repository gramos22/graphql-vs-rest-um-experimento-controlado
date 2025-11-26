from __future__ import annotations

import sys
from pathlib import Path


def _bootstrap_src() -> None:
    root = Path(__file__).parent
    src = root / "src"
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))


def main() -> int:
    _bootstrap_src()
    from app.main import main as cli_main  # pylint: disable=import-error

    return cli_main()


if __name__ == "__main__":
    raise SystemExit(main())
