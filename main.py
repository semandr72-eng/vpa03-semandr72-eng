"""Проверка обязательных разделов системного промпта."""

import argparse
import json
from pathlib import Path


REQUIRED_SECTIONS = [
    "Роль",
    "Задача",
    "Контекст",
    "Ограничения",
    "Формат результата",
    "Обработка неопределённости",
]


def validate_prompt(prompt_text):
    """Возвращает найденные и отсутствующие обязательные разделы."""
    headings = []

    for line in prompt_text.splitlines():
        line = line.strip()
        if line.startswith("## "):
            headings.append(line[3:].strip().casefold())

    found = [
        section
        for section in REQUIRED_SECTIONS
        if section.casefold() in headings
    ]
    missing = [
        section
        for section in REQUIRED_SECTIONS
        if section.casefold() not in headings
    ]

    return {"found": found, "missing": missing}


def print_report(result):
    """Выводит результат проверки в понятном виде."""
    total = len(REQUIRED_SECTIONS)
    found_count = len(result["found"])

    print(f"Найдено обязательных разделов: {found_count} из {total}")

    for section in result["found"]:
        print(f"[OK] {section}")

    for section in result["missing"]:
        print(f"[ОТСУТСТВУЕТ] {section}")

    if result["missing"]:
        print("Результат: промпт требует доработки.")
    else:
        print("Результат: все обязательные разделы присутствуют.")


def run_tests(test_file):
    """Проверяет примеры из JSON-файла."""
    data = json.loads(Path(test_file).read_text(encoding="utf-8"))
    failed = 0

    for case in data["cases"]:
        result = validate_prompt(case["prompt"])
        expected = case["expected_missing"]

        if result["missing"] == expected:
            print(f"[PASS] {case['name']}")
        else:
            failed += 1
            print(f"[FAIL] {case['name']}")
            print(f"  Ожидалось: {expected}")
            print(f"  Получено: {result['missing']}")

    total = len(data["cases"])
    print(f"Итого: {total - failed} успешно, {failed} с ошибками.")
    return failed


def main():
    parser = argparse.ArgumentParser(
        description="Проверка структуры системного промпта."
    )
    parser.add_argument("prompt_file", nargs="?", help="Путь к Markdown-промпту")
    parser.add_argument("--test", help="Путь к JSON-файлу с проверками")
    args = parser.parse_args()

    if args.test:
        failed = run_tests(args.test)
        raise SystemExit(1 if failed else 0)

    if not args.prompt_file:
        parser.error("Укажите файл промпта или используйте --test.")

    try:
        prompt_text = Path(args.prompt_file).read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Файл не найден: {args.prompt_file}")
        raise SystemExit(1)

    result = validate_prompt(prompt_text)
    print_report(result)
    raise SystemExit(1 if result["missing"] else 0)


if __name__ == "__main__":
    main()