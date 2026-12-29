from logging import error
from harness.registry.loader import load_blueprint

bp = load_blueprint("general_assistant")
print(bp.max_steps)
print(bp.model)

try:
    load_blueprint("invalid_assistant")
except Exception as e:
    print(e)
