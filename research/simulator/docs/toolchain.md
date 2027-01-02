# Local REA smoke test

[Configure private storage](../README.md#configure-private-storage) first. Run commands in `research/simulator` from Windows x64 PowerShell with Rust MSVC, Node.js 26.12.1 or later in the 26.x line, npm and Python 3.11+ on PATH.

```powershell
.\analysis\setup.ps1
python -m analysis.probe
```

Setup installs REA 7.2.0, Ghidra 12.2 and Temurin JDK 25.0.5.1+2 in the `tools/` subdirectory of `storage.root`, then runs the probe. The second command repeats only the check. Setup and REA use the `tmp/` subdirectory for temporary work. See the [native provider guide](https://rea.tools/guides/native/) and [experimental Windows support](https://github.com/morluto/rea/blob/main/docs/providers/windows-ghidra-p0.md).

**PROBE-01 · Validated on the fixture only.** The Rust unit test checked four inputs including unsigned wraparound. REA located the exported function and the Ghidra provider recovered multiplication by seven followed by addition of thirteen. The result described a signed integer although the source uses an unsigned integer. Static type inference remains uncertain. The harness checks arithmetic form and subject identity, not source equivalence.

The 2027-01-02 run used SHA-256 `8fff93c5b5e7c3023d928eabd19826785b1499ae09abb19e4f9fb7f78bf4e3b5`, evidence `ev_75be280cbbfbf9dfa98e8de4d2f405691c55e00505bed5fe8263dc0921a24b89`. Recompilation can change the fingerprint. Raw output stays in the local probe directory. This check says nothing about the reachability or runtime behavior of any game code.
