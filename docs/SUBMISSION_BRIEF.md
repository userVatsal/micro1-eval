# micro1 Eval Hackathon — Submission Brief (transcribed)

> Verbatim transcription of the "Eval Submission" page, kept here so the requirements live next to the code.
> The checklist at the bottom maps each requirement to where this repo satisfies it.

## Eval Submission

Read our participant's guide first.

### What you are submitting

AI models can look impressive in seconds, but they still break on tasks that need real expertise, edge cases and careful judgment. Your challenge is to find one of those gaps in a field you know well and turn it into an eval: a set of tasks, with a reliable way to score the answers, that shows where today's frontier AI models fail.

A strong submission has three things:

- **A real gap:** something an expert in your field can do reliably but current models get wrong. It should be a real limitation, not a trick question.
- **A rigorous eval:** clear tasks with defensible expected answers or a scoring rubric, covering edge cases and judgment calls, with a grader that doesn't produce false passes or false fails.
- **Reproducibility:** anyone can run your eval from scratch and get the same kind of results.

### Example (for illustration only)

A chartered accountant notices that AI models handle standard tax questions well but often get cross-border cases wrong, such as applying the wrong treaty rule when income arises in two countries. They write 10 realistic scenarios with expert-verified answers. They build a script that sends each one to several AI models and scores the answers automatically against a rubric covering the correct rule, the correct calculation and the reasoning. Their results show which types of cases models fail most often, and why.

You can choose any field: software, finance, legal, healthcare, science, engineering, design or beyond. We recommend 5–10 well-designed tasks. Quality matters more than quantity.

### Deadline

Submit before **Nov 9, 05:15 GMT (Nov 8, 9:15 PM PT)**. You can update your submission until then. Only your latest complete submission is evaluated.

### What to submit

1. **One .zip file** (max 50 MB) containing code and small supporting files, with a README.md at its root
2. **Video walkthrough link** (5 minutes max) in the field below and in your README
3. **Short description** in the field below and in your README

### Required in your README.md

1. **Short description:** a few sentences on the domain, the gap you found and your key finding.
2. **Video walkthrough link:** hosted on YouTube, Google Drive, Loom, Vimeo or similar. Anyone with the link must be able to open it without requesting access. It should cover the problem, why models fail, how your eval works and what your results show. You don't need to show your face, and an AI-generated voice is fine.
3. **Domain and expertise:** your field and the expertise your eval draws on.
4. **What it tests and why it matters:** what the eval measures, who it's for and why the gap matters in practice.
5. **Setup and run instructions:** steps that work from a clean environment, in one command where possible. Include how to supply API keys (for example, environment variables), plus approximate runtime and cost.
6. **Models tested and results:** exact model IDs or versions, the date of your run, settings (such as temperature and runs per task), and scores.
7. **Failure analysis:** where and why models fail.
8. **Prior work and sources:** anything that existed before the hackathon, and any existing benchmarks or datasets you used.

### Required elsewhere in your zip

- **Tasks:** inputs and expected outputs or grading criteria, covering edge cases and judgment calls, not only easy cases.
- **Scoring logic:** automated grading, a rubric or both, with an explanation of how scores are calculated. If you use an AI model as a grader, name it, include its prompt and explain how you checked its reliability.
- **Results:** raw model outputs and scores from your own run.
- **Dependencies:** a requirements file or equivalent, plus a `.env.example` listing any keys needed (without values).

### Do not include

- Videos or large datasets inside the zip. Host large files elsewhere and link them in your README.
- Confidential employer or client data, or private personal information.
- Third-party material you don't have the right to share.
- API keys, passwords or other credentials.

### How you'll be judged

Submissions are scored out of 100 using the judging rubric. A submission is scored only after it passes eligibility, completeness, integrity and reproducibility checks.

### Rules

- Solo participation only, with one submission per participant. Only your latest upload counts.
- Your submission must be your own original work. Disclose any prior work or existing benchmarks you build on.
- You may use AI coding tools, but you are responsible for the quality and correctness of your submission.
- Any form of cheating, including fabricated results, will result in disqualification.
- You must accept the micro1 Participant Agreement.

### Before you submit, confirm:

- [ ] Your README includes the video link and short description, and both fields above are filled in
- [ ] The video link opens without requesting access and plays with audio
- [ ] The eval runs from scratch using only your README
- [ ] Your results, raw model outputs and model versions are included
- [ ] Your zip opens, is under 50 MB and contains no keys or private data
- [ ] You've accepted the micro1 Participant Agreement

---

## Where this repo meets each requirement

| Requirement | Where |
|---|---|
| Tasks (inputs + expected outputs, edge cases, judgment calls) | `tasks/tasks.jsonl` (generated by `quanttrap/families.py`, reference solutions in code) |
| Scoring logic | `quanttrap/grader.py` (deterministic, no LLM judge); explained in README "Scoring" |
| Grader reliability evidence | `tests/` + `python run_eval.py selfcheck` |
| Results (raw outputs + scores) | `results/<run_id>/raw.jsonl`, `scores.jsonl`, `summary.md` |
| Dependencies | `requirements.txt`, `.env.example` |
| One-command run | `python run_eval.py run` |
| Zip under 50 MB, no keys | `python run_eval.py package` (builds zip, scans for key-like strings) |
