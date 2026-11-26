# METHOD_ONBOARDING.md — how to add a new method

Follow these steps, in order, whenever a `fix_plan.md` item says to get a method running.
Each numbered step may take its own Ralph iteration — that's fine. Record progress in
`methods/<name>/env.md` so the next iteration (which remembers nothing) can continue.

## 1. Read before installing
- Read the method's paper abstract and the repo README / INSTALL / environment files.
- Write in `METHODS.md` (per-method notes): Python version, PyTorch + CUDA version, extra
  compiled extensions, weights to download (+ size), licence, whether it needs RGB-D.
- Check the machine: `nvidia-smi` (driver, free GPU memory, other jobs running),
  `df -h ~` (free disk), `conda --version`.
- If the method has no public code or weights → mark `blocked (no code)` and stop.

## 2. Clone, pinned
```bash
git clone <repo> methods/<name>/upstream
git -C methods/<name>/upstream rev-parse HEAD   # write this commit into env.md
```
Always install from the official repo listed in METHODS.md, unmodified. Changes to a
method are Phase 2 experiments, recorded as patches in `methods/<name>/patches/`.

## 3. One conda environment per method
- Name: `bopseg-<name>` (e.g. `bopseg-cnos`). Never install into `base`, the system Python,
  or another method's environment. Methods need conflicting PyTorch/CUDA versions — that is
  why each gets its own.
- Prefer the repo's own `environment.yml` / `requirements.txt`; adjust only what's needed.
- No `sudo`. If something needs a CUDA compiler (nvcc) for building extensions, install it
  inside the env via conda (`cuda-toolkit` / `cuda-nvcc` matching the PyTorch CUDA version).
- Write every command you ran into `methods/<name>/env.md`, so the env can be rebuilt.

## 4. Weights
Download into `methods/<name>/upstream/…` (git-ignored). Note URLs and file sizes in env.md.

## 5. Smoke test with the method's own demo
Run the repo's own example/demo on its own sample image first. This proves the install works
before our data is involved. If it fails, fix the install — don't move on.

## 6. Adapter for our data
- Write `methods/<name>/run.sh` from `methods/_template/run.sh` (contract: `methods/README.md`).
- Templates: render from `data/models/` with the method's own renderer and its default
  number of views (template changes are a Phase 2 experiment, not part of onboarding).
- Output: `predictions.json` (BOP format) + `run_info.json`.
- If the method only does full 6D pose (e.g. SAM-6D), use only its 2D segmentation stage.

## 7. Small run, then full run
- Run on 2–3 dev frames. Check the output parses and the masks look plausible (save a few
  overlay images to `experiments/<ID>/vis/` and look at them).
- Then run the full dev split, evaluate with `eval/evaluate.py --append`, commit.

## Long jobs (installs, builds, full runs)
A single command has a time limit. For anything that may take more than a few minutes:
```bash
nohup <command> > methods/<name>/logs/<step>.log 2>&1 &
echo $! > methods/<name>/logs/<step>.pid
```
Then end the iteration with a note in `fix_plan.md` ("<step> running, log at …"). The next
iteration checks: still running (`ps -p $(cat …pid)`)? finished OK? failed (read the log
tail)? Never start a second GPU job while one is running.

## When to give up
Stuck on the same install error for 3 iterations → mark `blocked (<reason>)` in METHODS.md,
write the error summary in research_log.md, move to the next method. A human may fix it later.
