"""
pytest配置和fixtures
"""
import sys
import os
from pathlib import Path

# conftest.py is in tests/, so parent is tests, parent.parent is project root
project_root = Path(__file__).parent.parent
print(f"conftest: __file__ = {__file__}")
print(f"conftest: project_root = {project_root}")
print(f"conftest: Adding {project_root} to sys.path")
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
print(f"conftest: sys.path[:3] = {sys.path[:3]}")
