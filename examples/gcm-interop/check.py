"""Check one public NIST fixture. Does not accept arbitrary keys or messages."""
import argparse
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent


def wire_control():
    vector = json.loads((ROOT / "nist-5.json").read_text(encoding="utf-8"))
    ct, tag = (bytes.fromhex(vector[k]) for k in ("ciphertext", "tag"))
    if (len(ct), len(tag)) != (60, 16):
        raise ValueError("Unexpected NIST example 5 field lengths")
    expected = ct + tag
    # A mistaken packer and its matching unpacker can agree with each other.
    swapped = tag + ct
    round_trip = (swapped[16:], swapped[:16])
    if round_trip != (ct, tag) or swapped == expected:
        raise ValueError("The serialization control did not distinguish the two layouts")
    print("Swapped fields passed a local round trip and failed the 76-byte wire contract.")
    return expected


def check():
    expected = wire_control()
    env = dict(os.environ, GOTOOLCHAIN="local", GOPROXY="off", GOWORK="off")
    for command in (["go", "run", "vector.go"], ["node", "vector.mjs"]):
        result = subprocess.run(command, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                text=True, check=True, timeout=120)
        if result.stdout.strip() != expected.hex():
            raise ValueError(f"{command[0]} disagrees with the published fixture")
        print(f"{command[0]}: exact ciphertext, tag and recovered plaintext")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout-only", action="store_true", help="Skip the two library checks")
    if parser.parse_args().layout_only:
        wire_control()
    else:
        check()
