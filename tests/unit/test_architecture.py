import ast
from pathlib import Path

CORE = Path(__file__).parents[2] / "src" / "trader" / "core"


def imported_modules(path: Path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level < 2, f"{path.name}: relative import leaves core"
            if node.module == "trader":
                yield from (f"trader.{alias.name}" for alias in node.names)
            elif node.level == 0:
                yield node.module


def test_core_imports_no_other_layer():
    files = list(CORE.rglob("*.py"))
    assert files
    for path in files:
        for name in imported_modules(path):
            if name == "trader" or name.startswith("trader."):
                assert name.startswith("trader.core"), f"{path.name} imports {name}"
