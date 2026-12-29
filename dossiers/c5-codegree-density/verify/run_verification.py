"""Run the independent finite checks from the workspace root."""

from pathlib import Path
import subprocess


def main():
    directory = Path(__file__).resolve().parent.relative_to(Path.cwd())
    executable = directory / "seven_vertex.exe"
    commands = [
        ["python", "-O", "-B", (directory / "decode_appendix.py").as_posix()],
        ["g++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-static",
         (directory / "seven_vertex.cpp").as_posix(), "-o", executable.as_posix()],
        [str(executable), (directory / "bound-39045.decoded").as_posix(),
         (directory / "bound-discrepancy.decoded").as_posix()],
        ["python", "-O", "-B", (directory / "secondary_checks.py").as_posix()],
    ]
    for command in commands:
        print(subprocess.list2cmdline(command), flush=True)
        result = subprocess.run(command, check=False)
        print(f"exit_code={result.returncode}", flush=True)
        if result.returncode != 0:
            raise SystemExit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
