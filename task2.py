"""
Завдання 2. Сніжинка Коха через рекурсію.

Використання:
    python task2.py --level 4
    python task2.py --level 4 --size 400
    python task2.py                    # буде запитано рівень рекурсії

Параметри:
    --level / -l : рівень рекурсії (ціле число >= 0)
    --size  / -s : довжина сторони початкового трикутника (за замовчуванням 300)
"""

from __future__ import annotations

import argparse
import sys
import turtle


def koch_curve(t: turtle.Turtle, length: float, level: int) -> None:
    """Малює одну криву Коха довжиною length."""
    if level == 0:
        t.forward(length)
        return
    new_length = length / 3
    koch_curve(t, new_length, level - 1)
    t.left(60)
    koch_curve(t, new_length, level - 1)
    t.right(120)
    koch_curve(t, new_length, level - 1)
    t.left(60)
    koch_curve(t, new_length, level - 1)


def draw_snowflake(level: int, size: float) -> None:
    """Малює замкнуту сніжинку Коха з трьох кривих Коха."""
    screen = turtle.Screen()
    screen.title(f"Сніжинка Коха — рівень {level}")
    screen.bgcolor("white")
    screen.setup(width=900, height=900)

    t = turtle.Turtle()
    t.speed(0)
    t.color("#1f4ed8")
    t.hideturtle()

    # Розмістити трикутник приблизно по центру
    t.penup()
    t.goto(-size / 2, size / 3)
    t.pendown()

    for _ in range(3):
        koch_curve(t, size, level)
        t.right(120)

    turtle.done()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Сніжинка Коха через рекурсію.")
    parser.add_argument(
        "-l", "--level",
        type=int,
        default=None,
        help="Рівень рекурсії (ціле число >= 0)",
    )
    parser.add_argument(
        "-s", "--size",
        type=float,
        default=300.0,
        help="Довжина сторони початкового трикутника (за замовчуванням 300)",
    )
    return parser.parse_args()


def prompt_level() -> int:
    while True:
        raw = input("Введіть рівень рекурсії (ціле число >= 0): ").strip()
        try:
            value = int(raw)
            if value < 0:
                raise ValueError
            return value
        except ValueError:
            print("Некоректне значення. Очікується невід'ємне ціле.")


def main() -> int:
    args = parse_args()
    level = args.level if args.level is not None else prompt_level()
    if level < 0:
        print("[ERROR] Рівень рекурсії має бути >= 0", file=sys.stderr)
        return 1
    if args.size <= 0:
        print("[ERROR] Розмір має бути > 0", file=sys.stderr)
        return 1
    if level > 7:
        print(f"[WARN] Рівень {level} відмалюється довго.", file=sys.stderr)

    draw_snowflake(level=level, size=args.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
