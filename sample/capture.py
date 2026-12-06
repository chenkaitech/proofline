"""Reproduce reports with pytest 9.0.3 from the repository root."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
RUNS = [
    (101, "rc1", ["partial_refund"], 0),
    (102, "rc2", ["redelivery", "receipt"], 1),
    (103, "rc2", ["partial_refund"], 0),
]


def main():
    for run, build, names, expected_exit in RUNS:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "junit.xml"
            selection = ["sample/test_checkout.py::test_" + name for name in names]
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "--junitxml", str(target), *selection],
                cwd=ROOT, env={**os.environ, "PROOFLINE_BUILD": build, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"},
            )
            if result.returncode != expected_exit:
                raise RuntimeError(f"Unexpected pytest exit {result.returncode} for run {run}")
            root = ET.parse(target)
            cases = root.findall(".//testcase")
            if len(cases) != len(names):
                raise ValueError("Incomplete capture")
            # Omit machine identity and volatile timing. Retain JUnit case outcomes.
            for suite in root.iter("testsuite"):
                for attr in ("hostname", "timestamp", "time"):
                    suite.attrib.pop(attr, None)
            for case in cases:
                case.attrib.pop("time", None)
                for failure in case.findall("failure"):
                    # Assertion introspection includes process-local function addresses.
                    message = failure.attrib["message"].splitlines()[0]
                    failure.set("message", message)
                    failure.text = message
            ET.indent(root)
            report = ROOT / "reports" / f"{run}.xml"
            report.write_bytes(ET.tostring(root.getroot(), encoding="utf-8", xml_declaration=True))
            source = ROOT / "sample" / f"{build}.py"
            manifest = {
                "run": run, "build": build, "artifact_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                "junit": report.name, "report_sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
            }
            report.with_suffix(".json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
