from pathlib import Path
from harness.registry.schema import Blueprint

ROOT_DIR = Path(__file__).resolve().parent.parent
BLUEPRINTS_DIR = ROOT_DIR / "blueprint"

def load_blueprint(blueprint_id: str) -> Blueprint:
    file_path = BLUEPRINTS_DIR / f"{blueprint_id}.json"
    if not file_path.exists():
        raise FileNotFoundError(f"Blueprint '{blueprint_id}' not found")
    return Blueprint.model_validate_json(file_path.read_text(encoding="utf-8"))