import os
import shutil
from pathlib import Path
from typing import Callable


BACKUP_DIR_NAME = "env-backup"

# Каталоги, которые не нужно обходить.
BAN_LIST = {
    "node_modules",
    "venv",
    ".venv",
    "__pycache__",
    ".git",
    ".idea",
    ".mypy_cache",
    ".pytest_cache",
    "static",
    "media",
    BACKUP_DIR_NAME,
}


def is_env_file(filename: str) -> bool:
    """Проверяет, является ли файл env-файлом."""
    name = filename.lower()
    return name == ".env" or name.startswith(".env.") or name.endswith(".env") or ".env." in name


def normalize_path(value: str) -> Path:
    """Разворачивает пользовательский путь и приводит его к абсолютному виду."""
    value = value.strip().strip('"').strip("'")
    return Path(os.path.expandvars(value)).expanduser().resolve()


def prompt_directory(
    label: str,
    default: Path,
    *,
    must_exist: bool,
    input_func: Callable[[str], str] = input,
) -> Path:
    """Запрашивает каталог, повторяя ввод при некорректном значении."""
    while True:
        raw_value = input_func(f"{label} [{default}]: ")
        path = normalize_path(raw_value) if raw_value.strip() else default.resolve()

        if must_exist and not path.is_dir():
            print(f"Каталог не найден: {path}")
            continue
        if path.exists() and not path.is_dir():
            print(f"Указанный путь не является каталогом: {path}")
            continue
        return path


def _is_excluded_directory(path: Path, target_root: Path) -> bool:
    """Исключает служебные каталоги и текущий каталог бэкапа."""
    return path.name in BAN_LIST or path.resolve() == target_root


def collect_envs(source_root: str | Path, target_root: str | Path) -> int:
    """Копирует env-файлы проектов, сохраняя их относительную структуру."""
    source_root = Path(source_root).resolve()
    target_root = Path(target_root).resolve()

    if not source_root.is_dir():
        raise NotADirectoryError(f"Каталог-источник не найден: {source_root}")

    target_root.mkdir(parents=True, exist_ok=True)
    copied_count = 0

    # Каждый каталог верхнего уровня считаем отдельным проектом.
    for project_path in sorted(source_root.iterdir(), key=lambda path: path.name.lower()):
        if not project_path.is_dir() or _is_excluded_directory(project_path, target_root):
            continue

        print(f"\n--- Проверяю проект: {project_path.name} ---")
        found_envs: list[Path] = []

        for root, dirs, files in os.walk(project_path):
            root_path = Path(root)
            dirs[:] = [
                directory
                for directory in dirs
                if not _is_excluded_directory(root_path / directory, target_root)
            ]

            for filename in files:
                if is_env_file(filename):
                    found_envs.append(root_path / filename)

        if not found_envs:
            print("Нет env-файлов — пропускаю.")
            continue

        print(f"Найдено env-файлов: {len(found_envs)}")
        project_target = target_root / project_path.name

        for file_path in found_envs:
            relative_path = file_path.relative_to(project_path)
            destination = project_target / relative_path
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file_path, destination)
            copied_count += 1
            print(f"- Скопирован: {relative_path}")

    print(f"\nГотово! Скопировано env-файлов: {copied_count}. Результат: {target_root}")
    return copied_count


def main(input_func: Callable[[str], str] = input) -> None:
    current_directory = Path.cwd().resolve()
    print("Укажите пути или нажмите Enter, чтобы принять значение по умолчанию.")

    source_root = prompt_directory(
        "Папка-источник",
        current_directory,
        must_exist=True,
        input_func=input_func,
    )
    target_parent = prompt_directory(
        "Папка для сохранения env-backup",
        current_directory,
        must_exist=False,
        input_func=input_func,
    )
    target_root = target_parent / BACKUP_DIR_NAME

    print(f"Бэкап будет сохранён в: {target_root}")
    collect_envs(source_root, target_root)


if __name__ == "__main__":
    main()
