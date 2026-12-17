# EC Commentary — research-to-publication pipeline (alpha)

This directory is the **alpha, agent-in-the-loop** research-to-publication layer for EC
Commentary. It connects four research lenses (DeepSeek native search, Google AI Overview,
QQ/元宝 + WeChat, Grok/X) and the DO Kernel's case dossiers to the flagship publishing
surfaces. Distribution mechanics are tested; research, criticism and the final publish
decision are AI-run with an independent critic; the current alpha adapters still leave the
final publish action manual until the gates below are met.

## What is automated (and what is not)

| Step | Status | Where |
|---|---|---|
| Source watch (RSS/Atom → candidate queue) | automated | `ec/scripts/ec_pipeline.py watch` |
| Four-lens research (DeepSeek, Google/Gemini, QQ/WeChat, Grok/X) | automated; lead-finding scan, not a controlled comparison | `ec_pipeline.py lenses` / `ec_lenses.py` |
| Attention brief (hooks, X thread, Threads, Substack title/deck, Unknowns) | automated **seed**; not publishable and not a fact-check | `ec_pipeline.py attention` / `ec_attention.py` |
| Kairos editorial radar (short list, triggers, feed signals) | automated | `ec_pipeline.py radar` / `ec_radar.py` |
| One-pass research + attention + draft queue item | automated; item is `draft` with verification pending | `ec_pipeline.py auto` |
| Case intake + research prompt | automated | `ec_pipeline.py research` |
| Source packet, payload, report, critic | **agent-in-the-loop** | `ec/templates/story-prompt.md` + DSH skill `ec-research` (can consume the four lenses) |
| Structural audits | automated | `ec_pipeline.py audit` (verify/coord/suite/check-report) |
| Story scope + philosophy index | automated | `ec_pipeline.py scope` / `python -m do_kernel story-scope` |
| Native X / Threads receipt posting | automated and tested | `ec/scripts/cua_publish.py` |
| X thread posting | automated and tested | `cua_publish.publish_x_thread`; uses **Post all**; up to 12 posts |
| Substack article **draft** | automated, **alpha** | `cua_publish.py`; title/body setters; **formatting/publish/email manual** |
| Substack publishing / email | **manual** | publish from the Substack editor after review |
| GitHub commit/push | automated with `--push` | `ec/scripts/github_sync.py` |
| Engagement, replies, DMs, follows | **not automated** | deliberately out of scope |

## Broadcast levels

The default is now `broadcast.level = "growth"` — the user's instruction changed from
low-broadcast to **"don't shy away; the goal is for the avatar to be famous in a few
months."** Low-broadcast remains available as a dial.

| Level | What it does |
|---|---|
| `quiet` | drafts only; no public posts |
| `low` | native X + Threads receipts; no link in opening; weekly Substack draft; no engagement |
| `medium` | low + link-in-reply |
| **`growth` (default)** | native receipts; **X threads** where an item has `thread`; link as the final thread post when `link` is set; up to 2 receipts/day; weekly Substack draft |
| `high` | manual amplification; Substack mode publish is **not implemented** (kept manual) |

`growth` is mechanically louder, not an engagement bot: **no auto-replies, auto-follows,
auto-likes, DMs, quote-post bombing, or hashtag spam.** The public formats are native; the
link is not in the opening post. This is the compromise that answers the audience problem
without turning the account into spam.

```powershell
python ec\scripts\ec_pipeline.py amplify --level growth   # current default
python ec\scripts\ec_pipeline.py amplify --level low      # dial back down
```

The growth strategy (formats, cadence, 90-day plan, metrics, red lines) is in
[GROWTH.md](GROWTH.md).

## Four lens lanes

The four lenses are a **lead-finding scan**, not a poll and not a controlled comparison.
Each lane gets a different prompt, in a different product, at a different time; the
outputs are model summaries (Google AI Overview, 元宝's summary, Grok's X synthesis, a
bounded DeepSeek search report), not raw evidence. Keep the lens files separate, read the
differences as leads about what to check, and say whether a difference is one of date,
query, coverage, or frame. A difference caused by a stale or differently worded search is
not a "lens clash". The collector implements the lane each source actually needs:

| Lens | Source | Lane / method | Output |
|---|---|---|---|
| DeepSeek | DeepSeek native `web_search` + `web_fetch` | DSH headless, bounded (≤4 searches, stdin prompt) | `lens-deepseek.md` |
| Google | Google **AI Overview** (Gemini synthesis) | Firefox **outside** the GFW; dedicated window; screenshot → DSH vision transcription | `lens-google-gemini.md` |
| QQ | `https://so.qq.com/` (元宝) + **公众号** WeChat public accounts | Edge **inside** the GFW; UIA tree extraction | `lens-qq-wechat.md` |
| Grok | `https://x.com/i/grok` X search synthesis | Firefox **outside** the GFW; UIA extraction of the answer | `lens-grok-x.md` |

**Lane rule (learned live):** Edge is inside the GFW; Google times out there. Firefox is
inside the outside lane; Google, X and Grok work there. QQ works in Edge (and as a fallback
in Firefox). Never use the Edge lane for Google/Gemini. Never treat any lens as a poll or a
primary source; attribute claims and label Unknown. Google's AI Overview in particular
states "reportedly" claims as fact.

**A lens run is not publishable prose.** The 16 Dec pilot was published straight from the
attention brief and treated a missing fetch as an "Unknown" (it was withdrawn and deleted
by the account owner on 17 Dec); its Huang-status, date and
"zero H200 sales" errors are recorded in [`CORRECTIONS.md`](CORRECTIONS.md). Resolve names,
roles, dates and numbers against primary records (and use a fact's own date, not a
summariser's), then record the source ledger before any live publish. Items generated
from an attention brief start as `draft` with `verification.status = pending`;
`publish --live` skips them until `queue verify --id <id> --sources <ledger>` is recorded.

**Substack and Firefox:** Substack is a Firefox tab. The adapter currently expects the
Substack tab to be a dashboard or editor; after a draft it is an editor, and the next
automated draft should start by navigating to the dashboard. The pilot draft was filled
manually after a selector failure; this is documented in the alpha notes.

## Quick start

From `D:\2027Vault\DO Kernel`:

```powershell
# 1. See state and current broadcast level
python ec\scripts\ec_pipeline.py status

# 2. Fetch candidate stories from the watchlist (network; no posting)
python ec\scripts\ec_pipeline.py watch

# 2b. Kairos radar: what the avatar is actively watching
python ec\scripts\ec_pipeline.py radar list
python ec\scripts\ec_pipeline.py radar check --fetch
python ec\scripts\ec_pipeline.py radar due

# 3. Collect the four lenses for a topic (DeepSeek, Google, QQ/WeChat, Grok/X)
python ec\scripts\ec_pipeline.py lenses --topic "Nvidia China chip scandal and Lutnick" `
  --slug nvidia-lutnick --qq-query "英伟达 中国 芯片 卢特尼克" `
  --google-query "Nvidia China chip scandal Lutnick"

# 3b. Or one automated editorial pass (lenses -> attention brief -> queue item):
python ec\scripts\ec_pipeline.py auto --topic "Nvidia China chip scandal and Lutnick" `
  --slug nvidia-lutnick --qq-query "英伟达 中国 芯片 卢特尼克" `
  --google-query "Nvidia China chip scandal Lutnick"

# 4. Turn the lens run into a factual attention brief (hooks, X thread, Threads, Substack title)
python ec\scripts\ec_pipeline.py attention --topic "Nvidia China chip scandal and Lutnick" `
  --lens-dir ec\var\lenses\2026-12-16-nvidia-lutnick

# 5. Create a draft queue item from the brief (review before publishing; verification pending)
python ec\scripts\ec_queue_from_attention.py `
  --brief ec\var\lenses\2026-12-16-nvidia-lutnick\attention-brief.md `
  --slug nvidia-lutnick --id nvidia-lutnick-2026-12-16 --add

# 5b. After checking names, roles, dates and numbers against primary records, record the ledger
python ec\scripts\ec_pipeline.py queue verify --id nvidia-lutnick-2026-12-16 `
  --sources ec\var\lenses\<run>\sources.json

# 6. Turn a candidate into an inbox case + research prompt (optionally pre-collect lenses)
python ec\scripts\ec_pipeline.py research --candidate cand-xxxxxxxxxxxx --collect-lenses

# 7. In a DSH session, run the EC research loop on the prompt (see ec-research skill)
#    Outputs: reports/cases/<slug>/{research-notes,sources,payload_full,brief,report,critic-review,story-scope}.json/md

# 8. Audit and scope
python ec\scripts\ec_pipeline.py audit --case reports\cases\<slug>
python ec\scripts\ec_pipeline.py scope

# 9. Stage a receipt/anchor in ec\queue.json (copy ec\templates\queue-item.json)
#    Set status "draft" while reviewing; "ready" when a human has approved.

# 10. Dry-run publishing (default; no browser changes)
python ec\scripts\ec_pipeline.py publish
python ec\scripts\ec_pipeline.py publish --item <id> --live --approve

# 11. Push the kernel + philosophy story-scope index
python ec\scripts\ec_pipeline.py sync --push

# 12. One cycle for a scheduler
python ec\scripts\ec_pipeline.py run --live --approve --sync
```

**Prerequisites for `--live`:** `cua-driver` installed and running; Firefox open and logged
in to X, Threads and Substack; Edge open for the QQ/WeChat lane; the Substack tab on the
dashboard (not the editor); the machine unlocked. The adapter discovers the Firefox window,
selects the configured tabs, uses UIA `set_value` and name-targeted clicks, and verifies
state. It never deletes; test cleanup is manual.

**Substack caveat:** the alpha adapter creates an article draft with a plain title and body.
It does **not** preserve Markdown formatting/inline links, and it does not press Publish or
send email. Treat the draft as a staging surface; publication is a separate action.
The pilot (`229591946`) exposed that Substack's editor has **two title fields** — the
newsletter `Add a title...` and the `post-title` edit — and both must be set before
`Continue` accepts the post. It also showed that raw Markdown pastes as literal text; the
working rich-text path is: render Markdown to HTML (`ec/scripts/md_to_html.py`), open the
local HTML in a browser, copy the rendered page, and paste into the editor. That path was
tested and produced formatted paragraphs, bold/italics and clickable links. The adapter now
falls back to both title fields, but Substack remains the least reliable part of the alpha.

## Queue item

See [`templates/queue-item.json`](templates/queue-item.json). Minimum fields:

```json
{
  "id": "2026-12-17-example",
  "kind": "receipt",
  "status": "draft",
  "approval": "human",
  "title": "...",
  "text": "native X/Threads receipt (<=280 / <=500 chars); used for Threads and as X fallback",
  "thread": ["optional X thread posts, each <=280 chars; used at growth/high"],
  "platforms": ["x", "threads"],
  "source_case": "reports/cases/<slug>",
  "report": "reports/cases/<slug>/report.md",
  "publish_at": "2026-12-17T08:30:00+08:00"
}
```

- `kind: receipt` → X/Threads native post; no link in the opening post at `low`. At
  `growth`, an item with `thread` posts the thread (link becomes the final post if `link` is set).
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

`ec_pipeline.py research --collect-lenses` runs the four lenses first and includes their
directory in the prompt. `--agent dsh` invokes `dsh --profile headless` with the prompt via
stdin; this is alpha and consumes a real model turn. The default is to write the prompt and
let a DSH session run it.

The **attention brief** is a separate, faster layer: `ec_pipeline.py attention` reads the
four lens files and writes `attention-brief.md` (Four Internets table, strongest true
tension, ten hooks/titles, three native X receipts, an 8-post thread, Threads post, Substack
title/deck, Unknowns, anchor, blow-up vs dishonest, next three receipts). It is generated by
a bounded DeepSeek headless call; it is seed material, not a publish approval and not a
fact-check.

## Pilot — 16/17 Dec 2026

The first `FOUR INTERNETS` pilot was produced end-to-end (alpha; **not** a successful
template for publication — see the correction immediately below):

- Lenses: `ec/var/lenses/2026-12-16-nvidia-lutnick/`
- Attention brief: `attention-brief.md`; essay draft: `essay-draft.md`
- Queue item: `nvidia-lutnick-2026-12-16` (published 16 Dec; **withdrawn 17 Dec**)
- X: 8-post thread on `@Ghengisyan`; link reply posted to the thread; Threads: native
  post on `@nyaany` — **all deleted by the account owner on 17 Dec 2026**
- Substack: published 16 Dec at 21:43 CST, email + app delivery to everyone — **deleted by
  the account owner on 17 Dec 2026** (`Four Internets, One Witness, No Public Case List`)

The run surfaced five real alpha issues, now documented: the X thread verifier initially
reported false because the UIA tree contained hidden tabs; the Substack title selector
missed `Add a title...` and the separate `post-title` field; the publish loop did not mark
partial success; and the X inline link reply did not submit via the UIA `Reply` button
(clipboard paste + **Ctrl+Enter** worked). The verifier and partial-state handling are
patched; the Substack lane now uses the rendered-HTML paste path; the X reply is a manual
operator step. The pilot itself was reconciled in `ec/queue.json` after verifying each
platform.

**Correction, 17 Dec 2026.** The pilot was written directly from the attention brief by the
same agent that ran the lenses; it had no source packet, no independent critic, and no
fact-check. It is wrong in three substantive places and one minor one: it treats Jensen
Huang's status as an open question (he resigned on 12 Nov 2026 and the Nvidia board
reinstated him on 23 Nov 2026), it dates the Neal–Wyden release "two days earlier" when it
was 12 Nov (a month before the 14 Dec Warren release), and it repeats a stale April-2026
"zero H200 sales" claim when Nvidia reported $2.4bn of licensed Hopper data-centre sales to
China in the quarter ended 25 Oct 2026 and said on 17 Nov it had stopped shipping. The
correction, sources and replacement text are in [`CORRECTIONS.md`](CORRECTIONS.md). The
account owner deleted the Substack post, X thread, Threads post and X link reply on 17 Dec
2026; the queue item is marked `withdrawn`.

## Distribution skill (DSH skill `ec-publish`)

The `ec-publish` skill carries the publishing rules: native receipts, no link in the opening
post at low, no engagement automation, explicit publication instruction, Substack draft only, CUA preflight,
and GitHub sync. It points at the scripts in this directory.

## GitHub sync

`ec/scripts/github_sync.py` commits and pushes:

- `DO Kernel`: cases, reports, `ec/`, story scopes, alpha status.
- `Laozi Inspired Philosophy`: regenerated `Story Scopes.md` and its README link.

Default is a dry run. `--push` commits and pushes. The script refuses `.env`, cookies,
tokens, `ec/var/`, `automation-proof/`, sqlite state and similar files. It also requires
the ALPHA banner in the kernel README. Run `ec_pipeline.py sync --push` to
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

## Kairos editorial radar

The avatar keeps a **short list** of what it is actively watching: `ec/radar.json`, rendered
as [`radar.md`](radar.md). "Kairos" is a working name for the editorial persona; rename it
in `ec/radar.json` if a better name arrives.

The list is capped at **six active topics**, one marked `hot`. Each topic carries:

- the unresolved question (`why`) and the angle;
- `watch` indicators — the specific records/events that would move it;
- a dated `next_trigger` where one exists, plus a trigger note;
- the exact QQ / Google / Grok queries to run when it fires;
- a `kill` condition (what would make the piece die);
- recent feed signals matched from the daily watch sweep;
- the linked case/pilot (if any).

Current short list (17 Dec 2026):

| Status | Topic | Trigger |
|---|---|---|
| **HOT** | Nvidia / Lutnick: one witness, no public case list | **tonight, 22:00 CST** — Senate Banking hearing |
| watching | Japan: visible relief now, missing buyer later | FY2027 budget / BOJ / JGB auction |
| watching | AI tail risk: the state makes rules, not underwriting | backstop/insurance proposal or loss event |
| watching | Trump vs the BBC: who pays for speech risk? | 19 Jan 2027 deposition |
| watching | Alaska schools at $80k a student | carrier/regulator response |
| watching | The Range, Wilko, Homebase data breach | ICO/regulator/shared-vendor disclosure |

Parked: Liang (sensitive; no auto-monitoring) and Ant (archive; revisit on a new event).

**Monitoring mechanics.** `ec_pipeline.py watch` (the daily 08:30 cycle) matches each new
candidate against the radar's keywords and updates `signals` + `last_checked`; `radar check`
does the matching without fetching; `radar check --fetch` runs the watch sweep first; `radar
due` shows triggers inside 24 hours or overdue. `status` includes the radar summary. A
trigger is a reason to run the four lenses, not a quota to publish: run the lens queries,
apply the kill condition, and only then decide whether there is a piece.

`auto` does not pick a radar topic by itself; the operator chooses the topic (or the hot
one) and runs it. That is deliberate: the radar is the editorial shortlist, the human/agent
owns the decision.

## Alpha gates (before calling this beta)

1. At least 20 published cases with independent critic sign-off; corrections rate measured
   and falling.
2. Distribution runs for X, Threads and Substack across four weeks, including re-login and
   failure recovery.
3. Substack formatting + publish/email lane tested and documented (or deliberately kept
   manual in the beta policy).
4. At least two independent authors publishing under their own names with review.
5. A queue/run log with no accidental reposts and no unapproved live posts.

Until then: **distribution is tested; autonomy is not.** The final publish action is manual;
the account owner controls publication and corrections.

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
