"""Check that the installed or planned package came from this run's local channel."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--python", dest="python_version")
    target.add_argument("--solve", choices=["linux-aarch64", "osx-arm64"])
    args = parser.parse_args()

    channel = Path("channel").resolve()
    packages = json.loads((channel / "noarch" / "repodata.json").read_text())["packages.conda"]
    conda = os.environ.get("CONDA_EXE") or "conda"
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "consumer"
        command = [
            conda, "create", "--yes", "--prefix", str(prefix), "--override-channels",
            "-c", channel.as_uri(), "-c", "conda-forge", "-c", "conda-forge/label/python_rc",
        ]
        if args.solve:
            command += ["--platform", args.solve, "--dry-run", "--json", "excelcsvparsehelper-with-locking"]
            env = os.environ.copy()
            if args.solve == "osx-arm64":
                # Conda cannot detect the target macOS version from a Linux runner.
                env["CONDA_OVERRIDE_OSX"] = "15.0"
            plan = json.loads(subprocess.check_output(command, env=env))
            records = {row["name"]: row for row in plan["actions"]["LINK"]}
            assert "excelcsvparsehelper-with-locking" in records
            candidate = records["excelcsvparsehelper"]
            filename = candidate["dist_name"] + ".conda"
            assert candidate["base_url"].rstrip("/") == channel.as_uri(), candidate
            assert "__unix" in packages[filename]["depends"]
            print(f"{args.solve}: {records['excelcsvparsehelper-with-locking']['dist_name']} selects {filename}")
            return

        subprocess.run([*command, f"python={args.python_version}", "excelcsvparsehelper"], check=True)
        records = {row["name"]: row for row in
                   (json.loads(p.read_text()) for p in (prefix / "conda-meta").glob("*.json"))}
        candidate = records["excelcsvparsehelper"]
        filename = candidate["fn"]
        assert filename in packages and candidate["url"].startswith("file:"), candidate
        expected_hash = hashlib.sha256((channel / "noarch" / filename).read_bytes()).hexdigest()
        assert candidate["sha256"] == expected_hash, candidate
        assert records["python"]["version"].split(".")[:2] == args.python_version.split(".")
        assert ("__win" if os.name == "nt" else "__unix") in candidate["depends"]
        print(f"Testing {filename} on Python {records['python']['version']}", flush=True)
        subprocess.run([conda, "run", "--prefix", str(prefix), "python", "recipe/run_test.py"], check=True)


if __name__ == "__main__":
    main()
