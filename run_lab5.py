from __future__ import annotations

import os
import platform
import subprocess
import sys
import venv
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARTIFACTS = ROOT / "artifacts"
VENV_DIR = ROOT / ".venv"
IS_WINDOWS = os.name == "nt"
VENV_PYTHON = VENV_DIR / ("Scripts/python.exe" if IS_WINDOWS else "bin/python")


def run(command: list[str], label: str, log_path: Path | None = None) -> int:
    print(f"\n--- {label} ---", flush=True)
    print("$ " + " ".join(command), flush=True)
    completed = subprocess.run(
        command,
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    output = completed.stdout or ""
    print(output, end="" if output.endswith("\n") else "\n", flush=True)
    if log_path is not None:
        with log_path.open("a", encoding="utf-8") as stream:
            stream.write(f"\n--- {label} ---\n")
            stream.write("$ " + " ".join(command) + "\n")
            stream.write(output)
            if not output.endswith("\n"):
                stream.write("\n")
            stream.write(f"[exit code: {completed.returncode}]\n")
    return completed.returncode


def parse_junit(xml_path: Path) -> tuple[int, int, int, int, list[str]]:
    if not xml_path.exists():
        return 0, 0, 0, 0, ["Файл JUnit XML не создан; изучите pytest.log."]
    try:
        root = ET.parse(xml_path).getroot()
    except ET.ParseError as exc:
        return 0, 0, 0, 0, [f"Не удалось прочитать JUnit XML: {exc}"]

    cases = root.findall(".//testcase")
    total = len(cases)
    failed = sum(case.find("failure") is not None for case in cases)
    errors = sum(case.find("error") is not None for case in cases)
    skipped = sum(case.find("skipped") is not None for case in cases)
    details: list[str] = []
    for case in cases:
        name = case.attrib.get("name", "тест без имени")
        classname = case.attrib.get("classname", "")
        status = "SKIP" if case.find("skipped") is not None else (
            "FAIL" if case.find("failure") is not None or case.find("error") is not None else "PASS"
        )
        details.append(f"{status}: {classname}::{name}")
    return total, failed, errors, skipped, details


def main() -> int:
    ARTIFACTS.mkdir(exist_ok=True)
    log_path = ARTIFACTS / "pytest.log"
    results_path = ARTIFACTS / "Результаты_прогона.txt"
    junit_path = ARTIFACTS / "junit.xml"
    log_path.write_text("Лабораторная работа №5 — автоматизированное тестирование\n", encoding="utf-8")

    print("Лабораторная работа №5: автоматическая подготовка и запуск", flush=True)
    print(f"ОС: {platform.platform()}", flush=True)
    print(f"Системный Python: {platform.python_version()}", flush=True)
    if not ((3, 10) <= sys.version_info[:2] <= (3, 15)):
        print("ВНИМАНИЕ: методичка рассчитана на Python 3.10–3.15.", flush=True)

    if not VENV_PYTHON.exists():
        print("Создаю виртуальное окружение .venv...", flush=True)
        try:
            venv.EnvBuilder(with_pip=True).create(VENV_DIR)
        except Exception as exc:
            print(f"Не удалось создать виртуальное окружение: {exc}", flush=True)
            return 2

    setup_commands = [
        ([str(VENV_PYTHON), "-m", "pip", "install", "--upgrade", "pip"], "Обновление pip"),
        ([str(VENV_PYTHON), "-m", "pip", "install", "-r", "requirements.txt"], "Установка зависимостей"),
        ([str(VENV_PYTHON), "-m", "playwright", "install", "chromium"], "Установка Chromium"),
    ]
    for command, label in setup_commands:
        code = run(command, label, log_path)
        if code != 0:
            results_path.write_text(
                f"Подготовка остановилась на этапе: {label}\n"
                f"Код завершения: {code}\n"
                f"Подробный вывод: {log_path.name}\n",
                encoding="utf-8",
            )
            print("Подготовка не завершена. Проверьте интернет, Python и вывод выше.", flush=True)
            return code

    test_command = [
        str(VENV_PYTHON), "-m", "pytest", "-v", "test_login.py",
        f"--junitxml={junit_path}",
    ]
    test_code = run(test_command, "Запуск пяти UI-тестов", log_path)
    total, failed, errors, skipped, details = parse_junit(junit_path)
    passed = max(total - failed - errors - skipped, 0)

    lines = [
        "РЕЗУЛЬТАТЫ ЛОКАЛЬНОГО ПРОГОНА — ЛАБОРАТОРНАЯ РАБОТА №5",
        f"Дата и время: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"Операционная система: {platform.platform()}",
        f"Python: {platform.python_version()}",
        f"Всего тестов: {total}",
        f"Успешно (PASS): {passed}",
        f"С ошибкой (FAIL): {failed}",
        f"Ошибки запуска (ERROR): {errors}",
        f"Пропущено (SKIP): {skipped}",
        "",
        "Список проверок:",
        *(details or ["Pytest не сформировал список тестов; изучите pytest.log."]),
        "",
        f"Код завершения pytest: {test_code}",
        f"Подробный журнал: {log_path.name}",
        f"JUnit XML: {junit_path.name}",
        "Скриншоты: файлы *.png в этой папке, если соответствующие проверки дошли до снимка.",
    ]
    results_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n--- ИТОГ ---", flush=True)
    print("\n".join(lines), flush=True)
    print(f"\nРезультаты сохранены: {results_path}", flush=True)
    if test_code == 0 and total == 5 and failed == 0 and errors == 0:
        print("Все пять тестов прошли успешно.", flush=True)
        return 0
    print("Есть ошибки или неполный прогон. Не скрывайте их — изучите pytest.log.", flush=True)
    return test_code if test_code != 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
