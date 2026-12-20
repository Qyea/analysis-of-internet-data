"""Исполнение ноутбука Lab-11-Analysis.ipynb с выводами."""

import subprocess
from pathlib import Path

import nbformat
from nbclient import NotebookClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PATH = PROJECT_ROOT / "notebook" / "Lab-11-Analysis.ipynb"

_original_send_signal = subprocess.Popen.send_signal


def _safe_send_signal(self, signal_number):
    try:
        _original_send_signal(self, signal_number)
    except (PermissionError, ProcessLookupError):
        pass


subprocess.Popen.send_signal = _safe_send_signal

with open(PATH, encoding="utf-8") as file:
    notebook = nbformat.read(file, as_version=4)

client = NotebookClient(
    notebook,
    timeout=3600,
    kernel_name="python3",
    resources={"metadata": {"path": str(PATH.parent)}},
)

try:
    client.execute()
finally:
    with open(PATH, "w", encoding="utf-8") as file:
        nbformat.write(notebook, file)

print("ноутбук исполнен и сохранён с выводами")