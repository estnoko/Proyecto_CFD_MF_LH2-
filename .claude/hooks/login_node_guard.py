#!/usr/bin/env python3
"""PreToolUse hook (Bash): on an NLHPC LOGIN node, refuse to run simulations or heavy OpenFOAM
utilities directly. They must go through `sbatch` (cluster rule; meeting 15-10-2026, section 1.5).

Blocked when the command (any segment of a pipeline / && / ; chain) STARTS with:
  mpirun, mpiexec, any *Foam solver, blockMesh, snappyHexMesh, decomposePar, reconstructPar,
  redistributePar, setFields, setExprFields, topoSet, splitMeshRegions, mapFields, mapFieldsPar,
  extrudeMesh, refineMesh, postProcess, foamRun, Allrun*, or a job script run directly
  (bash/sh/./ submit*.sh, run*.sh).
Allowed: sbatch/srun/squeue/scancel, wmake/wclean, checkMesh, foamDictionary, editing, grep/tail of
logs, Python post-processing.  Compute nodes (inside a job) are never blocked.
Exit 2 = block (the message goes back to Claude); exit 0 = allow.
"""
import json, os, re, shlex, socket, sys

HEAVY = re.compile(r"^(mpirun|mpiexec|\w+Foam|blockMesh|snappyHexMesh|decomposePar|reconstructPar|"
                   r"reconstructParMesh|redistributePar|setFields|setExprFields|topoSet|splitMeshRegions|"
                   r"mapFields|mapFieldsPar|extrudeMesh|refineMesh|postProcess|foamRun|Allrun\S*)$")
SCRIPT = re.compile(r"(^|/)(submit\S*|run\S*|Allrun\S*)\.sh$|(^|/)Allrun\S*$")
WRAP = {"timeout", "nohup", "nice", "time", "env", "stdbuf", "exec", "command", "xargs"}


def login_node():
    if os.environ.get("SLURM_JOB_ID"):
        return False
    return re.match(r"^leftraru\d*", socket.gethostname()) is not None


def offending(cmd):
    for seg in re.split(r"\|\||&&|[;|\n&]", cmd):
        try:
            tok = shlex.split(seg, posix=True)
        except ValueError:
            tok = seg.split()
        while tok and (tok[0] in WRAP or re.match(r"^\w+=", tok[0]) or re.match(r"^-", tok[0])
                       or (tok[0].replace(".", "").isdigit())):
            tok = tok[1:]
        if not tok:
            continue
        exe = os.path.basename(tok[0])
        if HEAVY.match(exe):
            return exe
        if exe in ("bash", "sh", "source", ".") and len(tok) > 1 and SCRIPT.search(tok[1]):
            return f"{exe} {tok[1]}"
        if tok[0].startswith("./") and SCRIPT.search(tok[0]):
            return tok[0]
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    if data.get("tool_name") != "Bash" or not login_node():
        return 0
    bad = offending(data.get("tool_input", {}).get("command", ""))
    if bad:
        print(f"BLOCKED on login node {socket.gethostname()}: '{bad}' runs a simulation or heavy OpenFOAM "
              "utility. NLHPC rule: never run these on the login node. Put the commands in a job script and "
              "submit it with sbatch (see CLAUDE.md, cluster rules). Prepare the script, then ask the user to "
              "submit it or run `sbatch <script>`.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
