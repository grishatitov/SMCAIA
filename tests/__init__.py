import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
# Совместимые зависимости из .deps, если каталог подготовлен.
if (root / ".deps").is_dir():
    sys.path.insert(0, str(root / ".deps"))
# Те же импорты, что при запуске python src/main.py.
sys.path.insert(0, str(root / "src"))
