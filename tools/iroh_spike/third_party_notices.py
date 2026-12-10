#!/usr/bin/env python3
"""Writes the licence notices of the Rust crates linked into Cemu with the iroh connection (patch 0162).

Walks `cargo metadata` from this crate (smash4_iroh) through its normal (not build or dev) dependencies for one target,
and writes each crate's name, version, licence expression and its own licence / notice files (LICENSE*, LICENCE*,
COPYING*, NOTICE*, COPYRIGHT*) from the crate's source as cargo fetched it. Run after a cargo build (the sources are
in cargo's registry then).

    third_party_notices.py OUT_FILE [--target x86_64-pc-windows-msvc]
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PREFIXES = ("license", "licence", "copying", "notice", "copyright", "unlicense")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--target", default="x86_64-pc-windows-msvc")
    a = ap.parse_args()
    meta = json.loads(subprocess.check_output(
        ["cargo", "metadata", "--format-version", "1", "--locked", "--filter-platform", a.target],
        cwd=HERE))
    pkgs = {p["id"]: p for p in meta["packages"]}
    nodes = {n["id"]: n for n in meta["resolve"]["nodes"]}
    root = meta["resolve"]["root"]
    seen, todo = set(), [root]
    while todo:
        i = todo.pop()
        if i in seen:
            continue
        seen.add(i)
        if any("proc-macro" in t["kind"] for t in pkgs[i]["targets"]):
            continue                                  # (run by the compiler, not linked: nor are its own dependencies)
        for d in nodes[i]["deps"]:
            if any(k["kind"] is None for k in d["dep_kinds"]):
                todo.append(d["pkg"])
    seen.discard(root)
    seen = {i for i in seen if not any("proc-macro" in t["kind"] for t in pkgs[i]["targets"])}
    crates = sorted((pkgs[i] for i in seen), key=lambda p: (p["name"], p["version"]))
    out = []
    out.append("Third-party notices: the Rust crates in Cemu's iroh connection (patch 0162, CEMU_SMASH4_NET_TRANSPORT=iroh)")
    out.append("")
    out.append("Cemu.exe links tools/iroh_spike (smash4_iroh, MIT OR Apache-2.0) from the Smash4ModdingTests repository, built")
    out.append("with cargo from its Cargo.lock for %s, from the %d crates below (cargo metadata's list of its normal" % (a.target, len(crates)))
    out.append("dependencies, without the compiler's macro crates: a few of them may not end up in the program). Each one's licence and the")
    out.append("licence / notice files from its own source follow (a text the same as one given above, named). The Rust standard library")
    out.append("is under MIT OR Apache-2.0")
    out.append("(https://github.com/rust-lang/rust).")
    out.append("")
    out.append("Crates:")
    for p in crates:
        out.append("  %s %s: %s" % (p["name"], p["version"], p.get("license") or p.get("license_file") or "(not given)"))
    missing = []
    texts = {}                                        # a text already given in full: named, not repeated
    for p in crates:
        d = os.path.dirname(p["manifest_path"])
        files = sorted(f for f in os.listdir(d) if f.lower().startswith(PREFIXES) and os.path.isfile(os.path.join(d, f)))
        if p.get("license_file"):
            lf = os.path.normpath(os.path.join(d, p["license_file"]))
            if os.path.isfile(lf) and os.path.basename(lf) not in files:
                files.append(os.path.relpath(lf, d))
        out.append("")
        out.append("")
        out.append("==== %s %s (%s) ====" % (p["name"], p["version"], p.get("license") or p.get("license_file") or "licence not given"))
        if p.get("repository"):
            out.append("Source: " + p["repository"])
        if not files:
            missing.append(p["name"])
            out.append("(no licence file in the crate's source; its licence as the crate states it: %s)" % (p.get("license") or "not given"))
        for f in files:
            with open(os.path.join(d, f), encoding="utf-8", errors="replace") as fh:
                text = fh.read().replace("\r\n", "\n").rstrip()
            out.append("")
            key = " ".join(text.split())
            if key in texts:
                out.append("---- %s: the same text as %s's %s above ----" % (f, texts[key][0], texts[key][1]))
                continue
            texts[key] = ("%s %s" % (p["name"], p["version"]), f)
            out.append("---- %s ----" % f)
            out.append(text)
    with open(a.out, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write("\n".join(out) + "\n")
    print("%s: %d crates, %d without a licence file in their source%s" % (
        os.path.basename(a.out), len(crates), len(missing), (": " + ", ".join(missing)) if missing else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
