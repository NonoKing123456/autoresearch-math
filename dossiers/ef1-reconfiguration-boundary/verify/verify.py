"""Run the independent arithmetic, witness and graph checks."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from counterexamples import verify_witnesses
from four_agents import verify_four_agents
from local_obligations import verify_local_obligations


def check(condition, message):
    if not condition:
        print(message, flush=True)
        raise SystemExit(1)


def exhaustive_sweeps():
    source = Path(__file__).with_name("enumerate_boundary.cpp")
    with TemporaryDirectory(prefix="ef1-verification-") as directory:
        executable = Path(directory) / "enumerate_boundary.exe"
        subprocess.run(
            ["g++", "-O3", "-std=c++17", "-Wall", "-Wextra", str(source), "-o", str(executable)],
            check=True,
        )
        for n, limit in ((1, 32), (2, 10), (3, 9), (4, 7), (5, 5)):
            subprocess.run([str(executable), str(n), str(limit)], check=True)
    print("Exhaustive graph sweeps passed for n=1,2,3,4,5 through m=32,10,9,7,5 respectively.")


if __name__ == "__main__":
    verify_four_agents(check)
    verify_local_obligations(check)
    verify_witnesses(check)
    exhaustive_sweeps()
    print("ALL CHECKS PASSED")
