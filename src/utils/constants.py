from pathlib import Path

# Base
BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"
DATA_DIR = BASE_DIR / "data"

# Agent workspaces
WORKSPACE_ROOT = DATA_DIR / "workspaces"
AGENT_WORKSPACE_NAMES = ("coordinator", "coder", "code-reviewer", "researcher", "writer")
