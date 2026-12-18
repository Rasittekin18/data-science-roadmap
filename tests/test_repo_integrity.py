"""Repository-wide notebook, Python syntax, and module README integrity tests."""

import ast
import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
IGNORED_TOP_DIRS = {".git", ".github", "tests", "__pycache__", ".pytest_cache"}


def test_all_notebooks_are_valid_json_with_cells():
    """Tüm Jupyter notebook dosyaları geçerli JSON ve en az bir hücre içermelidir."""
    notebooks = [
        p for p in REPO_ROOT.rglob("*.ipynb") if ".ipynb_checkpoints" not in p.parts
    ]
    assert len(notebooks) >= 20

    for nb_path in notebooks:
        data = json.loads(nb_path.read_text(encoding="utf-8"))
        assert isinstance(data.get("cells"), list) and len(data["cells"]) > 0, (
            f"Boş veya bozuk notebook: {nb_path}"
        )
        assert "nbformat" in data, f"nbformat eksik: {nb_path}"


def test_all_python_files_parse_cleanly():
    """Repodaki tüm Python dosyaları sözdizimi hatası olmadan derlenebilmelidir."""
    py_files = [
        p
        for p in REPO_ROOT.rglob("*.py")
        if not any(part in {".venv", "venv", "__pycache__", ".git"} for part in p.parts)
    ]
    assert len(py_files) >= 5

    for py_path in py_files:
        ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))


def test_every_module_directory_has_readme():
    """Her modül klasöründe README.md bulunmalıdır."""
    module_dirs = [
        d for d in REPO_ROOT.iterdir() if d.is_dir() and d.name not in IGNORED_TOP_DIRS
    ]
    assert len(module_dirs) >= 6

    missing = [d.name for d in module_dirs if not (d / "README.md").exists()]
    assert not missing, f"README.md eksik modül klasörleri: {missing}"
