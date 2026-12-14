"""Create a data-only Blender command manifest from a prompt using MockDirector.

Run:
  python scripts/compile_mock_scene.py --prompt "A guard confronts the king" --seconds 12 --output outputs/king_scene.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.api.schemas import ProjectRequest  # noqa: E402
from app.core.mock_director import MockDirector  # noqa: E402
from app.core.scene_compiler import compile_scene_plan  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--seconds", type=int, default=12)
    parser.add_argument("--output", default="outputs/scene_commands.json")
    args = parser.parse_args()

    request = ProjectRequest(prompt=args.prompt, duration_seconds=args.seconds)
    plan = MockDirector().create_plan(request)
    commands = compile_scene_plan(plan)

    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(commands, indent=2), encoding="utf-8")
    print(f"SCENE_PLAN_MANIFEST={output}")


if __name__ == "__main__":
    main()
