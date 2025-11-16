import os
import sys


def generate_project_tree(startpath):
    """
    Генерирует дерево каталогов проекта для отслеживания структуры.
    """
    ignore_dirs = {'.git', '__pycache__', 'venv', 'env', '.idea', 'migrations'}
    ignore_files = {'.DS_Store', '*.pyc', '*.pyo', 'project_tree.py'}

    print("СТРУКТУРА ПРОЕКТА status_tech")
    print("=" * 50)

    for root, dirs, files in os.walk(startpath):
        # Исключаем игнорируемые директории
        dirs[:] = [d for d in dirs if d not in ignore_dirs]

        level = root.replace(startpath, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 2 * (level + 1)

        for file in files:
            if not any(file.endswith(ignored.replace('*', '')) for ignored in ignore_files):
                print(f"{subindent}{file}")


if __name__ == "__main__":
    project_path = os.path.dirname(os.path.abspath(__file__))
    generate_project_tree(project_path)