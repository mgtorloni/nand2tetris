import os
import re
from pathlib import Path
from cocotb_tools.runner import get_runner

TESTS_DIR = Path(__file__).resolve().parent
RTL_DIR = TESTS_DIR.parent
MODULE_RE = re.compile(r"^\s*module\s+([A-Za-z_][A-Za-z0-9_]*)\b", re.MULTILINE)


def discover_modules(verilog_files: list[Path]) -> list[str]:
    names: list[str] = []
    for path in verilog_files:
        text = path.read_text(encoding="utf-8")
        for match in MODULE_RE.finditer(text):
            name = match.group(1)
            if name not in names:
                names.append(name)
    return names


def main() -> None:
    sim = os.getenv("SIM", "icarus")
    sources = [RTL_DIR / "gates.v", RTL_DIR / "gates16.v"]
    modules = discover_modules(sources)

    gate_tests = {gate: f"test_{gate}" for gate in modules}

    for toplevel, testcase in gate_tests.items():
        build_dir = TESTS_DIR / "sim_build" / toplevel
        runner = get_runner(sim)
        runner.build(
            sources=sources,
            hdl_toplevel=toplevel,
            build_dir=build_dir,
            always=True,
        )
        runner.test(
            hdl_toplevel=toplevel,
            test_module="test_gates",  # or map each module to its own test file
            test_filter=rf"\.test_{toplevel}(/|$)",
            # testcase=testcase,
            build_dir=build_dir,
        )


if __name__ == "__main__":
    main()
