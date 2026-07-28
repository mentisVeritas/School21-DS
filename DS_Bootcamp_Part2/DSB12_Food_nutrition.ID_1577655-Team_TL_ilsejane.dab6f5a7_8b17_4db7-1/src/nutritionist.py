#!/usr/bin/env python3
"""CLI entrypoint: ingredient list -> forecast, nutrition facts, similar recipes."""
from __future__ import annotations

import sys
from pathlib import Path

_SRC = str(Path(__file__).resolve().parent)
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from recipes import Nutritionist  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        sys.stderr.write(
            "Usage: ./nutritionist.py milk, honey, jam\n"
            "       ./nutritionist.py \"milk, honey, jam\"\n"
            "       ./nutritionist.py --menu\n"
        )
        return 1
    if argv[1].strip() == "--menu":
        if len(argv) != 2:
            sys.stderr.write("Usage: ./nutritionist.py --menu\n")
            return 1
        try:
            app = Nutritionist()
            sys.stdout.write(app.daily_menu_report())
        except FileNotFoundError as e:
            sys.stderr.write(
                "Нет артефактов в src/data/. См. recipes.ipynb или: python src/recipes.py --train\n"
                f"Detail: {e}\n"
            )
            return 2
        except Exception as e:  # noqa: BLE001
            sys.stderr.write(f"Error: {e}\n")
            return 3
        return 0
    # Shell splits on spaces; join argv[1:] so "milk, honey, jam" works without quotes.
    raw = " ".join(x.strip() for x in argv[1:] if x.strip()).strip()
    if not raw:
        sys.stderr.write("Empty ingredient list.\n")
        return 1
    try:
        app = Nutritionist()
        sys.stdout.write(app.full_report(raw))
    except FileNotFoundError as e:
        sys.stderr.write(
            "Нет файлов в src/data/ (модель, CSV). Запустите из корня: python src/recipes.py --train "
            "(нужен full_format_recipes.json из materials/Epicurious_dataset.zip после git lfs pull; см. recipes.ipynb).\n"
            f"Detail: {e}\n"
        )
        return 2
    except Exception as e:  # noqa: BLE001 - school rule: avoid uncaught exceptions in user-facing CLI
        sys.stderr.write(f"Error: {e}\n")
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
