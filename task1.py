"""
Завдання 1. Рекурсивне копіювання файлів із сортуванням за розширенням.

Використання:
    python task1.py <source_dir> [<destination_dir>]

Якщо <destination_dir> не задано — використовується ./dist.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Рекурсивно копіює файли з source у destination, "
                    "сортуючи їх у піддиректорії за розширенням."
    )
    parser.add_argument(
        "source",
        type=Path,
        help="Шлях до вихідної директорії",
    )
    parser.add_argument(
        "destination",
        type=Path,
        nargs="?",
        default=Path("dist"),
        help="Шлях до директорії призначення (за замовчуванням: dist)",
    )
    return parser.parse_args()


def is_inside(child: Path, parent: Path) -> bool:
    """True, якщо child лежить всередині parent (резолвлені шляхи)."""
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def copy_file_by_extension(file_path: Path, destination_root: Path) -> None:
    """
    Копіює один файл у destination_root/<extension>/.
    Файли без розширення потрапляють у no_extension/.
    """
    extension = file_path.suffix.lstrip(".").lower() or "no_extension"
    target_dir = destination_root / extension

    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file_path, target_dir / file_path.name)
    except (OSError, shutil.Error) as exc:
        print(
            f"[WARN] Не вдалося скопіювати '{file_path}' -> '{target_dir}': {exc}",
            file=sys.stderr,
        )


def copy_files_recursively(
    source: Path,
    destination_root: Path,
    skip_path: Path | None = None,
) -> None:
    """
    Рекурсивно перебирає елементи source.
    Для директорій — викликає себе. Для файлів — копіює у destination_root за розширенням.
    skip_path дозволяє пропустити, наприклад, саму директорію призначення,
    якщо вона випадково лежить всередині source.
    """
    try:
        entries = list(source.iterdir())
    except PermissionError as exc:
        print(f"[WARN] Немає доступу до '{source}': {exc}", file=sys.stderr)
        return
    except OSError as exc:
        print(f"[ERROR] Не вдалося прочитати '{source}': {exc}", file=sys.stderr)
        return

    for entry in entries:
        try:
            if skip_path is not None and entry.resolve() == skip_path.resolve():
                continue

            if entry.is_symlink():
                # Пропускаємо симлінки, щоб не зациклитися
                continue
            if entry.is_dir():
                copy_files_recursively(entry, destination_root, skip_path)
            elif entry.is_file():
                copy_file_by_extension(entry, destination_root)
        except (OSError, PermissionError) as exc:
            print(f"[WARN] Пропущено '{entry}': {exc}", file=sys.stderr)


def main() -> int:
    args = parse_args()
    source: Path = args.source
    destination: Path = args.destination

    if not source.exists():
        print(f"[ERROR] Вихідна директорія не існує: {source}", file=sys.stderr)
        return 1
    if not source.is_dir():
        print(f"[ERROR] Шлях не є директорією: {source}", file=sys.stderr)
        return 1

    try:
        destination.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"[ERROR] Не вдалося створити '{destination}': {exc}", file=sys.stderr)
        return 1

    # Якщо destination всередині source — передаємо його як skip_path,
    # щоб не сканувати його під час обходу (інакше копіюватимемо вже скопійоване).
    skip = destination if is_inside(destination, source) else None

    copy_files_recursively(source, destination, skip_path=skip)
    print(f"[OK] Файли скопійовано до: {destination.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
