# Running OpenFOAM `Allrun` in the Background using tmux

## What is tmux?

**tmux** (Terminal Multiplexer) is a tool that lets you run programs in a virtual terminal session. Think of it like a "detachable window" — you can start a simulation, disconnect from it, close your laptop, and the simulation keeps running. Later, you can reconnect and see what's happening.

## Before You Start

1. Make your `Allrun` script executable:
   ```bash
   chmod +x Allrun
   ```

2. Source your OpenFOAM environment (if needed):
   ```bash
   source /opt/openfoam/etc/bashrc
   ```

## Quick Start: 3 Steps

### Step 1: Navigate to your case directory
```bash
cd /path/to/your/case
```
Replace `/path/to/your/case` with the actual path to your OpenFOAM case (e.g., `~/OpenFOAM/my-case`).

### Step 2: Start a detached tmux session
```bash
tmux new -s sim -d "./Allrun"
```
Note: use `./Allrun_continue` instead of `./Allrun` if the simulation has been already started and now it needs to start from an intermediate time-step. This prevents rewriting of fields.


### Step 3: Keep working!
Your simulation is now running in the background. Close the terminal, close your laptop—the simulation will continue.

---

## Understanding the Command

Break down of `tmux new -s sim -d "./Allrun"`:

| Component | What it does |
|-----------|-------------|
| `tmux` | The program we're using |
| `new` | Create a new tmux session |
| `-s sim` | Give the session a name: **`sim`** (short for "simulation"). You'll use this name to reconnect later. |
| `-d` | Start the session **d**etached (hidden in the background, not visible on screen). |
| `"./Allrun"` | The command to run inside tmux. `./Allrun` handles all logging internally. |

**Note**: `./Allrun` automatically creates and saves log files in your case directory, so no need for manual redirection.

---

## Useful Commands After Starting

| Command | What it does |
|---------|-------------|
| `tmux ls` | **L**i**s**t all running tmux sessions |
| `tmux attach -t sim` | **Attach** to the session named `sim` and see live output |
| `tmux kill-session -t sim` | Stop the simulation and close the session |
| `Ctrl-b d` | (While inside a tmux session) **D**etach — disconnect but keep the simulation running |

---

## Example: Full Workflow

```bash
# 1. Navigate to case
cd ~/OpenFOAM/my-case

# 2. Start the simulation detached
tmux new -s sim -d "./Allrun"

# Check it started:
tmux ls

# 3. You can now close the terminal or go do other work

# 4. Later, reconnect to see the output:
tmux attach -t sim

# 5. When ready to disconnect (keep simulation running):
# Press: Ctrl-b, then d

# 6. View logs (Allrun saves them automatically):
# Check your case directory for postProcessing/ or log.* files
```

---

## Tips for Students

- **Check progress**: Use `tmux attach -t sim` to see live output, or check OpenFOAM log files in your case directory.
- **Use descriptive names**: Instead of `sim`, use `-s case1-run1` or similar for multiple simulations.
- **OpenFOAM logs**: `./Allrun` automatically saves simulation logs and residuals. Check your case directory for `postProcessing/` or `log.*` files.
- **Multiple runs**: Use `./Allrun_continue` (instead of `./Allrun`) if restarting from an intermediate timestep to avoid rewriting fields.
