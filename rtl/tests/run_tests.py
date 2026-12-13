import os
import re
from pathlib import Path
from cocotb_tools.runner import get_runner
from dataclasses import dataclass

TESTS_DIR = Path(__file__).resolve().parent
RTL_DIR = TESTS_DIR.parent
MODULE_RE = re.compile(r"^\s*module\s+([A-Za-z_][A-Za-z0-9_]*)\b", re.MULTILINE)

os.environ.setdefault("COCOTB_LOG_LEVEL", "WARNING")
os.environ.setdefault("GPI_LOG_LEVEL", "WARNING")


@dataclass
class HdlToTestMapping:
    verilog_files: list[Path]
    test_file_name: str


def discover_modules(verilog_files: list[Path]) -> list[str]:
    names: list[str] = []
    for path in verilog_files:
        text = path.read_text(encoding="utf-8")
        for match in MODULE_RE.finditer(text):
            name = match.group(1)
            if name not in names:
                names.append(name)
    return names


def map_modules_to_tests(*mappings: HdlToTestMapping) -> dict[str, str]:
    module_to_test_module: dict[str, str] = {}

    for mapping in mappings:
        for mod in discover_modules(mapping.verilog_files):
            module_to_test_module[mod] = mapping.test_file_name

    return module_to_test_module


def main() -> None:
    sim = os.getenv("SIM", "icarus")
    all_sources = [
        RTL_DIR / "gates.v",
        RTL_DIR / "gates16.v",
        RTL_DIR / "adders.v",
        RTL_DIR / "alu.v",
    ]

    module_to_test_module = map_modules_to_tests(
        HdlToTestMapping([RTL_DIR / "gates.v", RTL_DIR / "gates16.v"], "test_gates"),
        HdlToTestMapping([RTL_DIR / "adders.v"], "test_adders"),
        HdlToTestMapping([RTL_DIR / "alu.v"], "test_alu"),
    )

    runner = get_runner(sim)

    for toplevel, test_module in module_to_test_module.items():
        build_dir = TESTS_DIR / "sim_build" / toplevel
        runner.build(
            sources=all_sources,
            hdl_toplevel=toplevel,
            build_dir=build_dir,
            always=True,
        )
        runner.test(
            hdl_toplevel=toplevel,
            test_module=test_module,
            test_filter=rf"\.test_{toplevel}(/|$)",
            build_dir=build_dir,
        )


if __name__ == "__main__":
    main()
