#!/usr/bin/env python3
"""Compatibility entry point for the standalone Claude repo's sync-skills.sh."""
import os
import sys
from pathlib import Path

os.execvp("node", ["node", str(Path(__file__).with_suffix(".ts")), *sys.argv[1:]])
