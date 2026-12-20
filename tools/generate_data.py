"""Генерация консолидированного набора данных для итогового дашборда."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.data_prep import main  # noqa: E402

if __name__ == "__main__":
    main()