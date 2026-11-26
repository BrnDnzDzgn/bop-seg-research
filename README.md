# bop-seg-research — step-by-step guide

Goal: let AI agents automatically try segmentation methods from the BOP challenge (CNOS,
SAM-6D, NIDS-Net, MUSE, …) on our airplane parts, compare them against NOCTIS, and keep
improving the best one — while you sleep.

## The idea in 5 sentences

1. **The agent** is Claude Code: a program that reads files, writes code and runs commands
   in this folder. You talk to it in the terminal by typing `claude`.
2. **The Ralph loop** (`ralph.sh`) is just a shell `for` loop that starts Claude Code again
   and again with the same instructions (`PROMPT.md`). Each round starts with an empty head;
   the agent "remembers" only through files (`fix_plan.md`, `research_log.md`, `results.tsv`).
3. **AutoResearch** is the rule set for *how* it experiments (`program.md`): one change at a
   time → run → measure → keep if better, otherwise undo → write down what was learned.
4. **The measurement** is `eval/evaluate.py`: it compares the predicted masks with
   *ground-truth masks* that you draw once, and outputs a score (AP).
5. Without ground truth there is no score, so the loop can't tell good from bad.
   **Drawing ground truth (step 4) is the main manual work — about 3–5 hours.**

```
YOU (once)                                   AGENT (in a loop, unattended)
──────────                                   ─────────────────────────────
1 install Claude Code                        ralph.sh
2 put CAD models + frames in data/             └─► claude -p PROMPT.md
3 (Claude helps you with 2 interactively)            ├─ reads fix_plan.md → picks 1 task
4 draw ground-truth masks in CVAT                    ├─ installs/runs a method on dev frames
5 check setup with Claude                            ├─ eval/evaluate.py → AP score
6 start ralph.sh on the GPU server                   ├─ keep/undo, log results.tsv
7 read results, run final test                       └─ git commit, exit → next round
```

---

## Step 0 — Which computer does what?

| Task | Where |
|---|---|
| Preparing data, drawing ground truth, talking to Claude | your Mac is fine |
| Running the methods (need an NVIDIA GPU + CUDA) and the loop | a Linux GPU machine (lab PC / uni server / cluster) |

Easiest: make this folder a git repo, push it to a **private** GitHub/GitLab repo, and
`git clone` it on the GPU machine. Large data (recordings) you copy over with `scp`/`rsync`.

```bash
cd bop-seg-research
git init && git add -A && git commit -m "initial scaffold"
```

## Step 1 — Install Claude Code (on the Mac AND on the GPU machine)

```bash
curl -fsSL https://claude.ai/install.sh | bash     # macOS / Linux
# open a new terminal, then:
claude --version                                   # should print a version number
```

First start, inside this folder:

```bash
cd bop-seg-research
claude
```

It asks you to log in (use your Claude account; on a server without a browser it shows a
link to open on your laptop). Claude automatically reads `CLAUDE.md` in this folder, so it
already knows what the project is. Type `/exit` to leave.

Python packages for the helper scripts — use a virtual environment (Ubuntu blocks
system-wide `pip install`):

```bash
python3 -m venv .venv              # once (if it fails: sudo apt install python3-venv)
source .venv/bin/activate          # in every new terminal
pip install -r eval/requirements.txt
```
 
## Step 2 — Put the data in

You need four things in `data/` (exact layout in `data/README.md`):

| What | Where |
|---|---|
| CAD models, one `.ply` per part, **in millimetres** | `data/models/obj_000001.ply`, … |
| Part names | `data/object_names.json`, e.g. `{"1": "left_wing", "2": "fuselage", "3": "screw_m3"}` |
| Frames from your ROS recordings (RGB + depth + camera intrinsics) | `data/scenes/000001/…` (one folder per recording) |
| Ground truth + splits | made in step 4 |

You don't have to write the conversion code yourself — this is a good first job for Claude
in **interactive** mode (you watch and approve). Start `claude` in the folder and paste:

> My CAD models are in `<path>` as `<STEP/STL/OBJ/…>`. Convert them to BOP format in
> `data/models/` (PLY, millimetres, plus models_info.json) and write the script to
> `tools/convert_models.py`. Check the units by printing each model's bounding box size
> and ask me if they look right. Also create `data/object_names.json` — ask me for the names.

> My ROS bags are in `<path>`. RGB topic `<…>`, depth topic `<…>`, camera_info topic `<…>`.
> Write `tools/extract_frames.py` that extracts every 10th synchronized RGB-D pair from each bag
> into `data/scenes/<6-digit scene id>/` in BOP format (rgb/, depth/, scene_camera.json).
> Run it on one bag first and show me how many frames came out.

(If you don't know the topic names, run `ros2 bag info <bag>` / `rosbag info <bag>`, or
just ask Claude to find them.)

## Step 3 — Pick the frames to annotate

```bash
python tools/prepare_annotation.py --per-scene 8
```

This copies 8 evenly spaced frames per recording to `annotation/to_label/` with names like
`s000001_f000120.png` (don't rename them — the scene/frame ids are read back from the
names) and writes `annotation/cvat_labels.json`.

Aim for **40–60 frames total**. Then look through them and swap in frames that are hard on
purpose: screws visible, parts overlapping, shiny surfaces, cluttered table.

## Step 4 — Draw ground-truth masks in CVAT

CVAT is a free annotation tool in the browser with Segment-Anything assistance: you click on
a part, it draws the mask.

> ⚠️ **Data privacy:** app.cvat.ai uploads your images to CVAT's cloud. If the airplane parts
> or lab images are confidential (industry partner?), ask your supervisor first, or run CVAT
> locally with Docker (https://github.com/cvat-ai/cvat — "Quick installation guide").

1. Create a free account at **https://app.cvat.ai**.
2. **Projects → +  → Create a new project.** Name: `acrambly-gt`. In the labels section switch
   to **Raw** and paste the content of `annotation/cvat_labels.json`. Submit.
3. Inside the project: **+ → Create a new task.** Upload all images from
   `annotation/to_label/`. Submit, then open the job.
4. For each image, for each visible part:
   - Left sidebar → **AI Tools → Interactors → Segment Anything** (if it's not offered on your
     plan, use the **polygon** or **brush** tool instead — slower but fine).
   - Pick the label (e.g. `screw_m3`), **left-click inside** the part (positive point),
     **right-click** on wrongly included areas (negative point), press **N** to finish.
   - Zoom in (mouse wheel) for screws.
5. Save often (**Ctrl+S**).
6. When done: **Actions → Export task dataset → format "COCO 1.0"** → download the zip →
   unzip. The file you need is `annotations/instances_default.json`.
7. Convert it, choosing 1–2 recordings to hold out as the **test** set:

```bash
python tools/cvat_to_gt.py path/to/annotations/instances_default.json --test-scenes 4
```

It prints how many masks you have per part. Then check: `python eval/evaluate.py` on GT-vs-GT
is done automatically by the agent in its first task (it must give AP = 100).

### Annotation rules (important — the score is only as good as these)

- Label **every** visible instance of **every** part in the image. A part you skip counts as
  a *false positive* for a method that correctly finds it.
- Draw only the **visible** area. Partly hidden part → mask the visible piece.
- One mask per physical object. Two identical screws = two separate masks.
- Ignore things that are not parts (hands, robot gripper, table).
- Same rules on every image. If unsure about a case, decide once and write it in
  `research_log.md` under "Context".

## Step 5 — Check the setup with Claude (interactive, ~15 min)

Fill in `config/dataset.yaml` (GPU, CUDA version — run `nvidia-smi` on the GPU machine).
Then on the GPU machine, in the folder, run `claude` and paste:

> Read CLAUDE.md, program.md and fix_plan.md. Do the "Data & evaluation" items of Phase 1:
> validate data/, and run the evaluator with the ground truth as predictions (must be AP 100).
> Then wrap my existing NOCTIS code (at `<path>`) as `methods/noctis/run.sh` following
> methods/README.md and run E001 on the dev split. Explain what you do as you go.

Doing the first baseline together with Claude means you see how it works before leaving it
alone.

## Step 6 — Start the loop (on the GPU machine)

Use `tmux` so the loop keeps running after you close the SSH connection:

```bash
tmux new -s ralph          # opens a session
cd bop-seg-research
./ralph.sh 3               # start small: 3 rounds, then read the logs
# detach: press Ctrl+B, then D.   Re-attach later: tmux attach -t ralph
```

What to watch:
- `logs/iter_*.log` — what the agent did in each round
- `fix_plan.md` — ticked items
- `experiments/results.tsv` — scores
- `git log --oneline` — one commit per round
- If a file called `STOP` appears, the agent needs you (missing data, broken GPU, …). Fix it,
  delete `STOP`, start again.

To stop: re-attach and press **Ctrl+C**.

If the first rounds look sensible, run longer: `./ralph.sh 30`. Each round uses your Claude
plan's usage, so start small and see how fast it goes.

**About permissions:** `ralph.sh` uses `--permission-mode auto --permission-prompts none` —
a built-in safety classifier approves or blocks each command, and anything that would need
your approval is simply refused instead of waiting. Still: run it under a normal user
account on the GPU machine, with no important credentials or data the agent could damage.
If auto mode isn't available on your plan, see the comment at the top of `ralph.sh`.

## Step 7 — Read the results and run the final test

- `research_log.md` has the comparison table and the agent's findings.
- When you're happy with a configuration, **you** run the held-out test once:

```bash
python eval/evaluate.py --pred experiments/<best_run>/predictions.json --split test
```

  If test AP is much lower than dev AP, the tuning overfit the dev frames.

---

## Folder layout

| Path | Who edits | What |
|---|---|---|
| `CLAUDE.md` | you | Read automatically by Claude Code in every session. |
| `program.md` | you | Research goals and rules (AutoResearch "constitution"). |
| `PROMPT.md` | you | What the agent does in each loop round. |
| `ralph.sh` | you | The loop. |
| `fix_plan.md` | agent | To-do list; agent ticks items and adds new ones. |
| `METHODS.md` | agent | Method registry: inputs, repo, status. |
| `research_log.md` | agent | Findings and reasoning. |
| `experiments/results.tsv` | agent | One row per run. |
| `methods/<name>/` | agent | Adapter per method (`run.sh`), upstream repo cloned inside. |
| `data/` | you (+ Claude interactively) | CAD, frames, ground truth. Read-only during the loop. |
| `eval/evaluate.py` | nobody | The frozen scoring script. |
| `tools/` | you | Annotation helpers (`prepare_annotation.py`, `cvat_to_gt.py`). |
| `annotation/` | you | Frames to label + CVAT label file. |
