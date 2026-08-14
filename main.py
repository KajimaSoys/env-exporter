import os
import shutil

# Папки, которые мы пропускаем
BAN_LIST = [
    'node_modules', 'venv', '.venv', '__pycache__',
    '.git', '.idea', '.mypy_cache', '.pytest_cache',
    'static', 'media'
]

# Маски env-файлов — максимально расширенные
ENV_PATTERNS = (
    '.env',
    '.env.',   # .env.production, .env.dev и т.п.
    '.env_',   # .env_local и т.п.
    '.envexample',  # редкие кастомные штуки
    'env',     # api.env и т.п.
)


def is_env_file(filename: str) -> bool:
    """Проверяет, является ли файл env-файлом."""
    name = filename.lower()
    # строго .env
    if name == '.env':
        return True

    # .env.*, *.env, *.env.*
    if name.startswith('.env.') or name.endswith('.env') or '.env.' in name or name.endswith('.env.example'):
        return True

    # грубая проверка на env в имени (как в api.env)
    if name.endswith('.env'):
        return True

    return False


def collect_envs(source_root: str, target_root: str):
    """
    source_root — директория, где лежат проекты (.pedagog, .vrchelper, ...)
    target_root — директория, куда копируем найденные .env файлы
    """

    # Создаём целевую директорию, если нет
    os.makedirs(target_root, exist_ok=True)

    # Перебираем ТОЛЬКО папки верхнего уровня — твоих проектов
    for project_name in os.listdir(source_root):
        project_path = os.path.join(source_root, project_name)
        if not os.path.isdir(project_path):
            continue

        print(f"\n--- Проверяю проект: {project_name} ---")

        found_envs = []

        # Рекурсивно проходим проект
        for root, dirs, files in os.walk(project_path):

            # Фильтруем игнорируемые директории
            dirs[:] = [d for d in dirs if d not in BAN_LIST]

            for file in files:
                if is_env_file(file):
                    full_path = os.path.join(root, file)
                    found_envs.append(full_path)

        if not found_envs:
            print("Нет env-файлов — пропускаю.")
            continue

        print(f"Найдено env-файлов: {len(found_envs)}")

        # Создаём папку проекта в целевой директории
        project_target = os.path.join(target_root, project_name)
        os.makedirs(project_target, exist_ok=True)

        # Копируем файлы с сохранением структуры
        for file_path in found_envs:

            # относительный путь внутри проекта
            rel_path = os.path.relpath(file_path, project_path)

            # итоговый путь
            dest_path = os.path.join(project_target, rel_path)

            # создаём промежуточные директории
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)

            # копируем файл
            shutil.copy2(file_path, dest_path)

            print(f"→ Скопировал: {rel_path}")

    print(f"\nГотово! Все env-файлы собраны в {target_root}")


if __name__ == "__main__":
    # НАСТРОЙКИ ДЛЯ ТЕБЯ — МОЖЕШЬ ПОМЕНЯТЬ ПУТИ
    SOURCE = r"D:\Programming"
    TARGET = r"D:\Programming\env-backup"

    collect_envs(SOURCE, TARGET)
