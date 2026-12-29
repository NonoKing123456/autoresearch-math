from runpy import run_path
from pathlib import Path

from finite_fields import check_cover, check_generators, check_graphs
from structure import main as structures

run_path(str(Path(__file__).with_name("bounds.py")), run_name="__main__")
structures()
check_generators()
check_cover(*check_graphs())
print("ALL CHECKS PASSED", flush=True)
