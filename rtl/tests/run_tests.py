import os
import re
from pathlib import Path
from cocotb_tools.runner import get_runner

TESTS_DIR = Path(__file__).resolve().parent
RTL_DIR = TESTS_DIR.parent
MODULE_RE = re.compile(r"^\s*module\s+([A-Za-z_][A-Za-z0-9_]*)\b", re.MULTILINE)
os.environ["COCOTB_LOG_LEVEL"] = "WARNING"
os.environ["GPI_LOG_LEVEL"] = "WARNING"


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
    gates_sources = [RTL_DIR / "gates.v", RTL_DIR / "gates16.v"]
    gates_modules = discover_modules(gates_sources)

    adders_file = RTL_DIR / "adders.v"
    adders_source = [*gates_sources, adders_file]
    adders_modules = discover_modules([adders_file])

    gate_tests = {gate: f"test_{gate}" for gate in gates_modules}
    adders_tests = {adder: f"test_{adder}" for adder in adders_modules}

    for toplevel, testcase in gate_tests.items():
        build_dir = TESTS_DIR / "sim_build" / toplevel
        runner = get_runner(sim)
        runner.build(
            sources=gates_sources,
            hdl_toplevel=toplevel,
            build_dir=build_dir,
            always=True,
        )
        runner.test(
            hdl_toplevel=toplevel,
            test_module="test_gates",
            # we actually can't pass testcase = testcate because we have parametised tests and cocotb adds a suffix
            # so we have to pass test_filter as below
            test_filter=rf"\.test_{toplevel}(/|$)",
            build_dir=build_dir,
        )

    for toplevel, testcase in adders_tests.items():
        build_dir = TESTS_DIR / "sim_build" / toplevel
        runner = get_runner(sim)
        runner.build(
            sources=adders_source,
            hdl_toplevel=toplevel,
            build_dir=build_dir,
            always=True,
        )
        runner.test(
            hdl_toplevel=toplevel,
            test_module="test_adders",
            test_filter=rf"\.test_{toplevel}(/|$)",
            build_dir=build_dir,
        )


if __name__ == "__main__":
    main()
