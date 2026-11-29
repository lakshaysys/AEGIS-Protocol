"""Compile the A.E.G.I.S. Circom commitment circuit.

Scope note: ``aegis_verifier.circom`` is a Poseidon commitment demo, not a
zero-knowledge machine-learning proof. Witness generation and Groth16 setup are
not performed here yet.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CIRCUIT_PATH = ROOT / "circuits" / "aegis_verifier.circom"
BUILD_DIR = ROOT / "build"


def run_pipeline() -> None:
    print("Initializing A.E.G.I.S. ZK circuit compilation pipeline...")

    if not CIRCUIT_PATH.exists():
        print(f"Critical error: circuit file not found at {CIRCUIT_PATH}")
        sys.exit(1)
    if shutil.which("circom") is None:
        print("Critical error: circom is not on PATH. Install it before compiling.")
        sys.exit(1)

    BUILD_DIR.mkdir(parents=True, exist_ok=True)

    print("Compiling Circom circuit to R1CS and WASM...")
    result = subprocess.run(
        [
            "circom",
            str(CIRCUIT_PATH),
            "--r1cs",
            "--wasm",
            "--sym",
            "-l",
            str(ROOT / "node_modules"),
            "-o",
            str(BUILD_DIR),
        ],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    if result.returncode != 0:
        print(f"Circom compilation failed:\n{result.stderr}")
        sys.exit(1)

    print(f"Circuit compiled successfully. Artifacts: {BUILD_DIR}")
    print("Note: this circuit is a Poseidon commitment demo, not a zk-ML proof.")


if __name__ == "__main__":
    run_pipeline()
