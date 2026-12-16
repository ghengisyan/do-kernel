# EC Commentary — research-to-publication pipeline (alpha)

This directory is the **alpha, agent-in-the-loop** distribution layer for EC Commentary. It
connects the DO Kernel's case dossiers to the flagship publishing surfaces without turning
the account into an engagement machine. Distribution mechanics are tested; research,
criticism and the final publish decision remain human-supervised until the gates below are
met. See [../STATUS.md](../STATUS.md).

## What is automated (and what is not)

| Step | Status | Where |
|---|---|---|
| Source watch (RSS/Atom → candidate queue) | automated | `ec/scripts/ec_pipeline.py watch` |
| Case intake + research prompt | automated | `ec_pipeline.py research` |
| Source packet, payload, report, critic | **agent-in-the-loop** | `ec/templates/story-prompt.md` + DSH skill `ec-research` |
| Structural audits | automated | `ec_pipeline.py audit` (verify/coord/suite/check-report) |
| Story scope + philosophy index | automated | `ec_pipeline.py scope` / `python -m do_kernel story-scope` |
| Native X / Threads receipt posting | automated and tested | `ec/scripts/cua_publish.py` |
| Substack article **draft** | automated and tested | `ec/scripts/cua_publish.py` (plain title/body; **formatting/publish not automated**) |
| Substack publishing / email | **manual** | publish from the Substack editor after review |
| GitHub commit/push | automated with `--push` | `ec/scripts/github_sync.py` |
| Engagement, replies, DMs, follows | **not automated** | deliberately out of scope |

## Low-broadcast policy

The default is `broadcast.level = "low"`:

- **Daily receipt:** one native post each on X and Threads. **No link in the opening post.**
  The link lives in the bio (Substack) or, when amplification is raised, in a reply.
- **Weekly anchor:** the long essay is placed on Substack as a **draft** for a human to
  format and publish; the weekly email is the only email.
- **No engagement automation:** no auto-replies, auto-follows, auto-likes, DMs, quote-post
  bombing, or hashtag spam. One post per platform per day.
- **No link tax:** on X/Threads the native receipt carries the idea; the Substack link is in
  the bio. A link in the opening post suppresses reach on both platforms; the pipeline does
  not add one unless the level says so.
- **Amplification is a dial, not a rewrite:** `ec_pipeline.py amplify --level medium|high`
  changes link placement/thread options. `medium` adds link-in-reply; `high` is reserved
  for manual amplification. **Substack publish is still manual in all levels.**

The user's instruction: publish on Substack and only link on X "will draw close to no
audience"; therefore the low level includes **native receipts on X and Threads**, not just
links. It stays mechanically low-broadcast by avoiding replies, engagement and volume.

## Quick start

From `D:\2027Vault\DO Kernel`:

```powershell
# 1. See state and current broadcast level
python ec\scripts\ec_pipeline.py status

# 2. Fetch candidate stories from the watchlist (network; no posting)
python ec\scripts\ec_pipeline.py watch

# 3. Turn a candidate into an inbox case + research prompt
python ec\scripts\ec_pipeline.py research --candidate cand-xxxxxxxxxxxx

# 4. In a DSH session, run the EC research loop on the prompt (see ec-research skill)
#    Outputs: reports/cases/<slug>/{research-notes,sources,payload_full,brief,report,critic-review,story-scope}.json/md

# 5. Audit and scope
python ec\scripts\ec_pipeline.py audit --case reports\cases\<slug>
python ec\scripts\ec_pipeline.py scope

# 6. Stage a receipt/anchor in ec\queue.json (copy ec\templates\queue-item.json)
#    Set status "draft" while reviewing; "ready" when a human has approved.

# 7. Dry-run publishing (default; no browser changes)
python ec\scripts\ec_pipeline.py publish
python ec\scripts\ec_pipeline.py publish --item <id> --live --approve

# 8. Push the kernel + philosophy story-scope index
python ec\scripts\ec_pipeline.py sync --push

# 9. One cycle for a scheduler
python ec\scripts\ec_pipeline.py run --live --approve --sync
```

**Prerequisites for `--live`:** `cua-driver` installed and running; Firefox open and logged
in to X, Threads and Substack; the Substack tab on the dashboard (not the editor); the
machine unlocked. The adapter discovers the Firefox window, selects the configured tabs,
uses UIA `set_value` and name-targeted clicks, and verifies state. It never deletes; test
cleanup is manual.

**Substack caveat:** the alpha adapter creates an article draft with a plain title and body.
It does **not** preserve Markdown formatting/inline links, and it does not press Publish or
send email. Treat the draft as a staging surface; the human editor formats and publishes.

## Queue item

See [`templates/queue-item.json`](templates/queue-item.json). Minimum fields:

```json
{
  "id": "2026-12-17-example",
  "kind": "receipt",
  "status": "draft",
  "approval": "human",
  "title": "...",
  "text": "native X/Threads receipt (<=280 / <=500 chars)",
  "platforms": ["x", "threads"],
  "source_case": "reports/cases/<slug>",
  "report": "reports/cases/<slug>/report.md",
  "publish_at": "2026-12-17T08:30:00+08:00"
}
```

- `kind: receipt` → X/Threads native post; no link in the opening post at `low`.
- `kind: anchor` → Substack article **draft** (set `substack.title`, `substack.body_path`,
  `substack.mode: "draft"`). Add `platforms: []` unless you also want a native teaser.
- `approval: "human"` requires `--approve` (or `approve` command) for `--live`.
  `approval: "auto"` is only for receipts that were pre-approved in a reviewed queue item.
- `publish` skips `archive` items and non-due items. It never publishes archive/founding
  reports automatically.

## Research loop (DSH skill `ec-research`)

The research step is a **DSH agent turn**, not a hidden script. Load the `ec-research`
skill, read the candidate's `research-prompt.md`, and produce the case files described in
[`templates/story-prompt.md`](templates/story-prompt.md). The prompt includes a kill test
(no case if no documented, two-sided contradiction), the DO Kernel audit commands, the
independent critic gate, and the story-scope/philosophy reference requirement.

`ec_pipeline.py research --agent dsh` can invoke `dsh --profile headless` with the prompt;
this is **alpha and untested** and consumes a real model turn. The default is to write the
prompt and let a DSH session run it.

## Distribution skill (DSH skill `ec-publish`)

The `ec-publish` skill carries the publishing rules: native receipts, no link in the opening
post at low, no engagement automation, human approval, Substack draft only, CUA preflight,
and GitHub sync. It points at the scripts in this directory.

## GitHub sync

`ec/scripts/github_sync.py` commits and pushes:

- `DO Kernel`: cases, reports, `ec/`, story scopes, alpha status.
- `Laozi Inspired Philosophy`: regenerated `Story Scopes.md` and its README link.

Default is a dry run. `--push` commits and pushes. The script refuses `.env`, cookies,
tokens, `ec/var/`, `automation-proof/`, sqlite state and similar files. It also requires
`STATUS.md` and the ALPHA banner in the kernel README. Run `ec_pipeline.py sync --push` to
regenerate the story-scope index first.

## Scheduling

`ec/schedule/run_cycle.ps1` is the scheduler entry point; it writes a daily log to
`ec/var/cycle-YYYYMMDD.log`. `ec/schedule/register_task.ps1` registers a Windows Task
Scheduler job. The default registration is a **dry run** at 08:30 local time (watch +
dry-run publish; no posts, no pushes). To go live, re-register explicitly:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ec\schedule\register_task.ps1 -Live -Approve -Push
```

On this machine the current task is `EC Commentary Daily (dry run)` (Ready, daily 08:30).
Live publishing still requires Firefox logged in and the machine unlocked at the run time.

## Alpha gates (before calling this beta)

1. At least 20 published cases with independent critic sign-off; corrections rate measured
   and falling.
2. Distribution runs for X, Threads and Substack across four weeks, including re-login and
   failure recovery.
3. Substack formatting + publish/email lane tested and documented (or deliberately kept
   manual in the beta policy).
4. At least two independent authors publishing under their own names with review.
5. A queue/run log with no accidental reposts and no unapproved live posts.

Until then: **distribution is tested; autonomy is not.** The human editor presses the
publish button and owns the correction.

## Security and ethics

- No credentials in the repo or queue; CUA uses the logged-in browser profile, not stored
  passwords. `ec/var/` is gitignored; do not commit it.
- Do not run live automation while you are using the machine: CUA sends real keystrokes and
  clicks. Use a dedicated Firefox window/desktop and check focus.
- Sensitive cases (death, minors, ongoing trials, vulnerable people) are never auto-posted;
  the critic/editor gate is mandatory and the case gets its own review. No social-media kit
  for a death; no minor names; no motive speculation; no graphic detail.
- The kernel checks structure, not truth. Do not use "the kernel proves" language.
- `--live` is explicit; there is no silent autopublish. `run` without `--live` only watches
  and dry-runs.
