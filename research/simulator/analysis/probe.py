"""Verify the Windows REA provider with a Rust fixture owned by this project."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

if __package__:
    from .storage import data_path, output, tool_env
else:  # Also support the original "python analysis/probe.py" command.
    from storage import data_path, output, tool_env


def rea(directory, name, *args):
    directory = output(directory)
    directory.mkdir(parents=True, exist_ok=True)
    tools = data_path("tools")
    env = dict(tool_env(), JAVA_HOME=str(tools / "jdk-25.0.5.1+2"),
               GHIDRA_INSTALL_DIR=str(tools / "ghidra_12.2_PUBLIC"))
    env["PATH"] = str(Path(env["JAVA_HOME"]) / "bin") + os.pathsep + env["PATH"]
    cli = tools / "node_modules/rea-agents/scripts/rea.mjs"
    path = output(directory / f"{name}.json")
    with path.open("wb") as out:
        subprocess.run(["node", cli, *args, "--no-retain", "--json"],
                       stdout=out, cwd=directory, env=env, check=True, timeout=240)
    return json.loads(path.read_bytes())


def check():
    directory = data_path("probe")
    directory.mkdir(parents=True, exist_ok=True)
    src = Path(__file__).resolve().parents[1] / "fixtures/timing_probe.rs"
    subprocess.run(["rustc", "--test", src, "-o", "check.exe"], cwd=directory, env=tool_env(), check=True)
    subprocess.run([directory / "check.exe"], cwd=directory, check=True)
    subprocess.run(["rustc", "--crate-type", "cdylib", "-C", "opt-level=2", "-C",
                    "panic=abort", "-C", "link-arg=/NOENTRY", src, "-o", "probe.dll"],
                   cwd=directory, env=tool_env(), check=True)
    digest = hashlib.sha256((directory / "probe.dll").read_bytes()).hexdigest()
    exports = rea(directory, "exports", "inspect-native-exports", "probe.dll")
    entry, = [row for row in exports["normalized_result"]["exports"]
              if row["name"] == "segment_time"]
    result = rea(directory, "formula", "decompile", "probe.dll", entry["address"],
                 "--provider", "ghidra")
    for evidence in (exports, result):
        if evidence["subject"]["identity"]["sha256"] != digest:
            raise ValueError("Fixture fingerprint mismatch")
    if not re.search(r"return\s+\w+\s*\*\s*7\s*\+\s*(?:13|0xd)\s*;",
                     result["normalized_result"], re.I):
        raise ValueError("Unexpected formula. Review the local fixture evidence.")
    print("Arithmetic verified", digest, result["evidence_id"])


if __name__ == "__main__":
    check()
