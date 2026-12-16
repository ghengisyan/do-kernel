Here are the complete, runnable extensions for both files—adding **formal risk-density scoring** to `ECKernel.lean` and building the **Automated Execution-Trace Fetcher** plus **SQLite/CSV Batch Exporter** directly into `compiler.py` using only the Python standard library.

---

1. Updated `ECKernel.lean` (Adds Formal Risk-Density & Violation Counters)

Save this as `ECKernel.lean`. Lean now computes `unfundedCount`, `boxShiftCount`, `strippedCount`, and a weighted `riskScore` directly inside the verified report so your batch rankings are deterministic.

lean

```
import Lean

open Lean

namespace ECKernel

/-! ## 1. Discourse Ontology Types -/

inductive WorldSplit where
  | OneWorld   -- Self-contained observable/historical world
  | TwoWorlds  -- Appeals to a hidden ground, creator, or moral essence
  deriving DecidableEq, Repr, FromJson, ToJson

inductive EpistemicPosture where
  | Law        -- Claims exceptionless, universal, 100% necessity
  | Pattern    -- Claims revisable, confidence-graded (<100%) survival maps
  deriving DecidableEq, Repr, FromJson, ToJson

structure Claim where
  id         : String
  actor      : String
  text       : String
  world      : WorldSplit
  posture    : EpistemicPosture
  confidence : Nat            -- 100 = claimed necessity; < 100 = revisable confidence
  units      : List String    -- Concrete boundaries/resources ("what counts as one")
  deriving DecidableEq, Repr, FromJson, ToJson

structure InferenceStep where
  premiseId       : String
  conclusionId    : String
  connective      : String    -- e.g., "therefore", "means", "proves"
  isExplicitWeave : Bool      -- True only if cross-quadrant translation (会通) is declared
  deriving DecidableEq, Repr, FromJson, ToJson

/-! ## 2. De-Yi Differential & Welfare Position Types -/

structure WelfarePosition where
  positionName         : String
  declaredPromise      : String
  actual1PMechanism    : String
  upsideCapturer       : String
  lossAbsorber         : String
  hasFundedUnderwriter : Bool
  deriving DecidableEq, Repr, FromJson, ToJson

structure AuditPayload where
  topic     : String
  claims    : List Claim
  steps     : List InferenceStep
  positions : List WelfarePosition
  deriving DecidableEq, Repr, FromJson, ToJson

/-! ## 3. Formal Kernel Diagnostics & Risk-Density Scoring -/

inductive KernelViolation where
  | StrippedUnits      (claimId actor detail : String)
  | LawInflatedAs1P    (claimId actor : String)
  | UnmarkedBoxShift   (fromId toId fromBox toBox connective : String)
  | UnfundedLiability  (position upsideCapturer lossAbsorber : String)
  deriving DecidableEq, Repr, FromJson, ToJson

inductive FMode where
  | f4_Then -- Approved for coordinated action
  | f6_Now  -- Halted: contradictions/smuggling require axis & underwriter exposure
  deriving DecidableEq, Repr, FromJson, ToJson

structure AuditReport where
  topic         : String
  routedMode    : FMode
  violations    : List KernelViolation
  validClaims   : Nat
  totalClaims   : Nat
  unfundedCount : Nat
  boxShiftCount : Nat
  strippedCount : Nat
  riskScore     : Nat -- Weighted: UnfundedLiability*3 + UnmarkedBoxShift*2 + StrippedUnits*1
  deriving DecidableEq, Repr, FromJson, ToJson

def boxLabel (w : WorldSplit) (p : EpistemicPosture) : String :=
  match w, p with
  | .OneWorld,  .Law     => "1L (Immanent Law)"
  | .TwoWorlds, .Law     => "2L (Transcendent Ground)"
  | .OneWorld,  .Pattern => "1P (Survival Pattern)"
  | .TwoWorlds, .Pattern => "2P (Mythopoetic Periphery)"

def checkClaims (claims : List Claim) : List KernelViolation :=
  claims.foldl (fun acc c =>
    let acc1 :=
      if c.units.isEmpty then
        acc ++ [.StrippedUnits c.id c.actor s!"Unitless abstraction in: '{c.text}'"]
      else acc
    if c.world == .OneWorld && c.posture == .Pattern && c.confidence >= 100 then
      acc1 ++ [.LawInflatedAs1P c.id c.actor]
    else acc1
  ) []

def findClaim (claims : List Claim) (cid : String) : Option Claim :=
  claims.find? (fun c => c.id == cid)

def checkSteps (claims : List Claim) (steps : List InferenceStep) : List KernelViolation :=
  steps.foldl (fun acc s =>
    if s.isExplicitWeave then acc
    else
      match findClaim claims s.premiseId, findClaim claims s.conclusionId with
      | some p, some c =>
          let b1 := boxLabel p.world p.posture
          let b2 := boxLabel c.world c.posture
          if b1 != b2 then
            acc ++ [.UnmarkedBoxShift p.id c.id b1 b2 s.connective]
          else acc
      | _, _ => acc
  ) []

def checkWelfare (positions : List WelfarePosition) : List KernelViolation :=
  positions.foldl (fun acc pos =>
    if !pos.hasFundedUnderwriter || (pos.upsideCapturer != pos.lossAbsorber) then
      acc ++ [.UnfundedLiability pos.positionName pos.upsideCapturer pos.lossAbsorber]
    else acc
  ) []

def runKernel (payload : AuditPayload) : AuditReport :=
  let vClaims  := checkClaims payload.claims
  let vSteps   := checkSteps payload.claims payload.steps
  let vWelfare := checkWelfare payload.positions
  let allViolations := vClaims ++ vSteps ++ vWelfare
  let unfunded := vWelfare.length
  let shifts   := vSteps.length
  let stripped := vClaims.length
  let score    := (unfunded * 3) + (shifts * 2) + stripped
  let mode     := if allViolations.isEmpty then .f4_Then else .f6_Now
  { topic         := payload.topic
    routedMode    := mode
    violations    := allViolations
    validClaims   := payload.claims.length - stripped
    totalClaims   := payload.claims.length
    unfundedCount := unfunded
    boxShiftCount := shifts
    strippedCount := stripped
    riskScore     := score }

end ECKernel

def main (args : List String) : IO Unit := do
  match args with
  | [filePath] =>
      let raw ← IO.FS.readFile filePath
      match Json.parse raw with
      | .error err =>
          IO.eprintln s!"JSON Parse Error: {err}"
          IO.Process.exit 1
      | .ok json =>
          match fromJson? (α := ECKernel.AuditPayload) json with
          | .error err =>
              IO.eprintln s!"Schema Mismatch: {err}"
              IO.Process.exit 1
          | .ok payload =>
              let report := ECKernel.runKernel payload
              IO.println (toJson report).pretty
  | _ =>
      IO.eprintln "Usage: lean --run ECKernel.lean <payload.json>"
      IO.Process.exit 1
```

Use code with caution.

---

2. Full `compiler.py` (Auto-Trace Fetcher + Lean Bridge + SQLite/CSV Batch Exporter)

Save this complete file as `compiler.py`. It works with zero third-party Python packages:

- **Auto-Trace Fetcher:** When `--trace` is omitted (or missing in batch mode), the LLM generates targeted forensic search queries (looking for financial filings, liability exclusions, lobbying disclosures, and empirical failure rates) and fetches live evidence via `TAVILY_API_KEY` (if set) or a built-in zero-key web fallback.
- **Batch SQLite + CSV Exporter:** Run `--batch-dir ./corpus` to process an entire folder overnight, log every audit into `ec_audits.db`, and export `ec_ranked_audits.csv` sorted by `risk_score`, `unfunded_count`, and `box_shift_count`.

python

```
import argparse
import csv
import html
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

QUERY_GEN_PROMPT = """
You are the forensic investigator for the Evolutionary Cybernetics (EC) De-Yi Computer.
Given a DECLARED TEXT (speech, policy, corporate charter, medical guideline), generate 3 targeted search queries to uncover the ACTUAL EXECUTION TRACE:
1. Financial incentives, lobbying, or capital flows behind the actors.
2. Legal liability exclusions, arbitration clauses, or regulatory capture effects.
3. Empirical failure rates, real-world externalities, or counter-evidence.

Return strictly a JSON object:
{"queries": ["query 1", "query 2", "query 3"]}
"""

EXTRACTION_SYSTEM_PROMPT = """
You are the extraction front-end for the Evolutionary Cybernetics (EC) 1P Contract Compiler.
Given a DECLARED TEXT and an EXECUTION TRACE, extract a strict JSON object matching this exact schema:

{
  "topic": "string",
  "claims": [
    {
      "id": "C1",
      "actor": "Speaker or Institution",
      "text": "Exact paraphrase of claim",
      "world": "OneWorld" | "TwoWorlds",
      "posture": "Law" | "Pattern",
      "confidence": 0-100,
      "units": ["concrete resource, metric, or human boundary; empty [] if stripped"]
    }
  ],
  "steps": [
    {
      "premiseId": "C1",
      "conclusionId": "C2",
      "connective": "therefore | means | proves | demands",
      "isExplicitWeave": false
    }
  ],
  "positions": [
    {
      "positionName": "Specific stakeholder group (e.g., Household Ratepayer, Startup Builder, Mid-Career Worker)",
      "declaredPromise": "What the 1L/2L rhetoric claims happens to them",
      "actual1PMechanism": "What the execution trace actually does to their welfare/costs",
      "upsideCapturer": "Who captures the equity, rent, or margin",
      "lossAbsorber": "Who absorbs the financial, physical, or tail-risk loss",
      "hasFundedUnderwriter": false
    }
  ]
}

Rules:
- Tag "OneWorld" if no hidden creator/moral essence is invoked; "TwoWorlds" if cosmic morality, natural rights, or hidden essences are invoked.
- Tag "Law" if claimed as 100% inevitable/universal necessity; "Pattern" if probabilistic/revisable (<100).
- Leave "units" empty [] if the claim uses unitless numbers, abstract nouns, or stripped boundaries.
- Set "hasFundedUnderwriter" to true ONLY if the execution trace shows the upsideCapturer posts binding financial liability when the bet fails.
"""

RENDERER_SYSTEM_PROMPT = """
You are the 1P Contract Compiler renderer. Using the extracted payload and the formal Lean 4 verification report, output a sharp, jargon-free 1P Welfare & Risk-Transfer Ledger:
1. Discursive Audit Table (Actor | Declared Register | Smuggling / Stripped-Unit Flag)
2. Welfare Position Breakdown (How the conflict hits specific positions in the system: Declared Promise vs. Actual 1P Ledger, Upside Capturer, Loss Absorber)
3. Emergent Kernel Questions (3 uncomfortable, concrete questions exposed by Lean's f6_Now violations).
"""

SAMPLE_PAYLOAD = {
    "topic": "US-China GPU Controls & Open vs. Closed Frontier AI (Dec 2026)",
    "claims": [
        {
            "id": "C1",
            "actor": "Closed-Lab / Hawk Faction",
            "text": "Unrestricted frontier models threaten democratic survival and will break encryption within 12 months.",
            "world": "TwoWorlds",
            "posture": "Law",
            "confidence": 100,
            "units": ["encryption_keys", "frontier_model_weights"]
        },
        {
            "id": "C2",
            "actor": "Closed-Lab / Hawk Faction",
            "text": "Therefore strict export bans and third-party safety gates are required.",
            "world": "OneWorld",
            "posture": "Pattern",
            "confidence": 70,
            "units": ["export_licenses", "compliance_audits"]
        },
        {
            "id": "C3",
            "actor": "Hardware / Open-Weight Faction",
            "text": "Compute ubiquity inevitably creates vastly superior abundance for everyone.",
            "world": "OneWorld",
            "posture": "Law",
            "confidence": 100,
            "units": []
        }
    ],
    "steps": [
        {
            "premiseId": "C1",
            "conclusionId": "C2",
            "connective": "therefore",
            "isExplicitWeave": False
        }
    ],
    "positions": [
        {
            "positionName": "US Household Utility Ratepayer",
            "declaredPromise": "National security and broad economic abundance.",
            "actual1PMechanism": "Grid demand rises toward 95 GW while residential electric bills absorb infrastructure inflation.",
            "upsideCapturer": "Hyperscalers & GPU Vendors",
            "lossAbsorber": "Household Ratepayers",
            "hasFundedUnderwriter": False
        },
        {
            "positionName": "Independent Startup Builder",
            "declaredPromise": "Safe innovation ecosystem or democratized open weights.",
            "actual1PMechanism": "Locked out by compliance moats under 2L rules, or left holding uninsured tail-risk liability under open weights.",
            "upsideCapturer": "Frontier Labs & Cloud Vendors",
            "lossAbsorber": "Independent Developers",
            "hasFundedUnderwriter": False
        }
    ]
}


# ---------------------------------------------------------------------------
# 1. LLM & Automated Execution-Trace Fetcher
# ---------------------------------------------------------------------------

def call_llm(system_prompt: str, user_prompt: str, json_mode: bool = False) -> str:
    api_key = os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL", "https://openai.com").rstrip("/")
    model = os.environ.get("EC_MODEL", "gpt-4o")

    if not api_key:
        raise RuntimeError("Set OPENAI_API_KEY (and optional OPENAI_BASE_URL / EC_MODEL).")

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.2
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]


def web_search_snippets(query: str, max_results: int = 4) -> list[str]:
    """Fetches search snippets via Tavily API if configured, else zero-key DuckDuckGo Lite."""
    tavily_key = os.environ.get("TAVILY_API_KEY")
    if tavily_key:
        req = urllib.request.Request(
            "https://tavily.com",
            data=json.dumps({
                "api_key": tavily_key,
                "query": query,
                "search_depth": "basic",
                "max_results": max_results
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return [
                f"- {r.get('title', '')}: {r.get('content', '')} ({r.get('url', '')})"
                for r in data.get("results", [])
            ]

    # Zero-key fallback: DuckDuckGo Lite HTML endpoint
    encoded = urllib.parse.urlencode({"q": query}).encode("utf-8")
    req = urllib.request.Request(
        "https://duckduckgo.com",
        data=encoded,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; ECKernelBot/1.0)",
            "Content-Type": "application/x-www-form-urlencoded"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw_html = resp.read().decode("utf-8", errors="ignore")
        snippets = re.findall(r'class="result-snippet"[^>]*>(.*?)</td>', raw_html, re.S)
        cleaned = []
        for s in snippets[:max_results]:
            text = re.sub(r"<[^>]+>", "", html.unescape(s)).strip()
            text = re.sub(r"\s+", " ", text)
            if text:
                cleaned.append(f"- {text}")
        return cleaned if cleaned else [f"- [No live results returned for: {query}]"]
    except Exception as exc:
        return [f"- [Search fallback error for '{query}': {exc}]"]


def fetch_execution_trace(declared_text: str) -> str:
    """Generates forensic queries from declared rhetoric and gathers external execution traces."""
    q_raw = call_llm(QUERY_GEN_PROMPT, declared_text[:6000], json_mode=True)
    queries = json.loads(q_raw).get("queries", [])
    sections = []
    for q in queries[:3]:
        hits = web_search_snippets(q)
        sections.append(f"### Query: {q}\n" + "\n".join(hits))
        time.sleep(0.5)
    return "\n\n".join(sections)


# ---------------------------------------------------------------------------
# 2. Lean 4 Kernel Runner
# ---------------------------------------------------------------------------

def run_lean_kernel(payload_path: str, lean_file: str = "ECKernel.lean") -> dict:
    proc = subprocess.run(
        ["lean", "--run", lean_file, payload_path],
        capture_output=True,
        text=True
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Lean Kernel failed:\n{proc.stderr}")
    return json.loads(proc.stdout)


# ---------------------------------------------------------------------------
# 3. SQLite & CSV Batch Exporter
# ---------------------------------------------------------------------------

def init_db(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript("""
```

Use code with caution.

CREATE TABLE IF NOT EXISTS audits (  
doc_id TEXT PRIMARY KEY,  
topic TEXT,  
routed_mode TEXT,  
total_claims INTEGER,  
valid_claims INTEGER,  
unfunded_count INTEGER,  
box_shift_count INTEGER,  
stripped_count INTEGER,  
risk_score INTEGER,  
ledger_markdown TEXT,  
updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP  
);  
CREATE TABLE IF NOT EXISTS welfare_positions (  
id INTEGER PRIMARY KEY AUTOINCREMENT,  
doc_id TEXT,  
position_name TEXT,  
declared_promise TEXT,  
actual_1p_mechanism TEXT,  
upside_capturer TEXT,  
loss_absorber TEXT,  
has_funded_underwriter INTEGER,  
FOREIGN KEY(doc_id) REFERENCES audits(doc_id)  
);  
""")  
conn.commit()  
return conn

def save_to_db(conn: sqlite3.Connection, doc_id: str, payload: dict, report: dict, ledger_md: str):  
cur = conn.cursor()  
cur.execute("""  
INSERT OR REPLACE INTO audits (  
doc_id, topic, routed_mode, total_claims, valid_claims,  
unfunded_count, box_shift_count, stripped_count, risk_score, ledger_markdown  
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)  
""", (  
doc_id,  
report["topic"],  
report["routedMode"],  
report["totalClaims"],  
report["validClaims"],  
report["unfundedCount"],  
report["boxShiftCount"],  
report["strippedCount"],  
report["riskScore"],  
ledger_md  
))  
cur.execute("DELETE FROM welfare_positions WHERE doc_id = ?", (doc_id,))  
for pos in payload.get("positions", []):  
cur.execute("""  
INSERT INTO welfare_positions (  
doc_id, position_name, declared_promise, actual_1p_mechanism,  
upside_capturer, loss_absorber, has_funded_underwriter  
) VALUES (?, ?, ?, ?, ?, ?, ?)  
""", (  
doc_id,  
pos.get("positionName", ""),  
pos.get("declaredPromise", ""),  
pos.get("actual1PMechanism", ""),  
pos.get("upsideCapturer", ""),  
pos.get("lossAbsorber", ""),  
1 if pos.get("hasFundedUnderwriter") else 0  
))  
conn.commit()

def export_ranked_csv(conn: sqlite3.Connection, csv_path: str):  
cur = conn.cursor()  
rows = cur.execute("""  
SELECT doc_id, topic, routed_mode, risk_score, unfunded_count,  
box_shift_count, stripped_count, valid_claims, total_claims, updated_at  
FROM audits  
ORDER BY risk_score DESC, unfunded_count DESC, box_shift_count DESC  
""").fetchall()

headers = [  
"doc_id", "topic", "routed_mode", "risk_score", "unfunded_liabilities",  
"unmarked_box_shifts", "stripped_units", "valid_claims", "total_claims", "updated_at"  
]  
with open(csv_path, "w", newline="", encoding="utf-8") as f:  
writer = csv.writer(f)  
writer.writerow(headers)  
writer.writerows(rows)

---------------------------------------------------------------------------

4. End-to-End Document Processor & CLI

---------------------------------------------------------------------------

def process_single_document(  
doc_id: str,  
declared_text: str,  
trace_text: str | None,  
work_dir: Path,  
conn: sqlite3.Connection,  
render_ledger: bool = True  
) -> tuple[dict, str]:  
if not trace_text:  
print(f" [Auto-Trace] Fetching external execution evidence for '{doc_id}'...")  
trace_text = fetch_execution_trace(declared_text)  
(work_dir / f"{doc_id}.auto_trace.txt").write_text(trace_text, encoding="utf-8")

print(f" [Extract] Compiling claims & welfare positions for '{doc_id}'...")  
raw_json = call_llm(  
EXTRACTION_SYSTEM_PROMPT,  
f"=== DECLARED TEXT ===\n{declared_text}\n\n=== EXECUTION TRACE ===\n{trace_text}",  
json_mode=True  
)  
payload_file = work_dir / f"{doc_id}.payload.json"  
payload_file.write_text(raw_json, encoding="utf-8")  
payload = json.loads(raw_json)

print(f" [Lean 4] Running formal kernel verification on '{doc_id}'...")  
report = run_lean_kernel(str(payload_file))

ledger_md = ""  
if render_ledger:  
print(f" [Render] Generating 1P Welfare Ledger for '{doc_id}'...")  
ledger_md = call_llm(  
RENDERER_SYSTEM_PROMPT,  
f"=== EXTRACTED PAYLOAD ===\n{raw_json}\n\n=== LEAN REPORT ===\n{json.dumps(report, indent=2)}"  
)  
(work_dir / f"{doc_id}.[ledger.md](http://ledger.md/)").write_text(ledger_md, encoding="utf-8")

save_to_db(conn, doc_id, payload, report, ledger_md)  
return report, ledger_md

def main():  
parser = argparse.ArgumentParser(description="EC 1P Contract & Welfare Ledger Compiler")  
parser.add_argument("--declared", help="Path to declared rhetoric file (.txt/.md)")  
parser.add_argument("--trace", help="Optional path to execution trace file (auto-fetched if omitted)")  
parser.add_argument("--batch-dir", help="Folder of documents to process overnight")  
parser.add_argument("--db", default="ec_audits.db", help="SQLite output path (default: ec_audits.db)")  
parser.add_argument("--csv", default="ec_ranked_audits.csv", help="Ranked CSV output path")  
parser.add_argument("--dry-run", action="store_true", help="Verify Lean + SQLite + CSV using built-in sample")  
args = parser.parse_args()

work_dir = Path("ec_artifacts")  
work_dir.mkdir(exist_ok=True)  
conn = init_db(args.db)

if args.dry_run:  
sample_path = work_dir / "sample.payload.json"  
sample_path.write_text(json.dumps(SAMPLE_PAYLOAD, indent=2), encoding="utf-8")  
report = run_lean_kernel(str(sample_path))  
save_to_db(conn, "sample_dec2026_ai", SAMPLE_PAYLOAD, report, "[Dry-run: LLM ledger skipped]")  
export_ranked_csv(conn, args.csv)  
print(json.dumps(report, indent=2))  
print(f"\n[OK] Logged to {args.db} and exported ranked CSV to {args.csv}")  
return

if args.batch_dir:  
batch_path = Path(args.batch_dir)  
files = sorted(  
p for p in batch_path.iterdir()  
if p.suffix in {".txt", ".md"} and not p.name.endswith(".trace.txt")  
)  
if not files:  
sys.exit(f"No .txt or .md files found in {batch_path}")

print(f"[Batch] Processing {len(files)} documents from {batch_path}...")  
for fpath in files:  
doc_id = fpath.stem  
declared_text = fpath.read_text(encoding="utf-8")  
paired_trace = batch_path / f"{doc_id}.trace.txt"  
trace_text = paired_trace.read_text(encoding="utf-8") if paired_trace.exists() else None  
try:  
report, _ = process_single_document(doc_id, declared_text, trace_text, work_dir, conn)  
print(f" -> {doc_id}: mode={report['routedMode']} | riskScore={report['riskScore']}")  
except Exception as exc:  
print(f" [ERROR] {doc_id} failed: {exc}")

export_ranked_csv(conn, args.csv)  
print(f"\n[Done] Ranked batch results saved to {args.csv} and {args.db}")  
return

if args.declared:  
dpath = Path(args.declared)  
declared_text = dpath.read_text(encoding="utf-8")  
trace_text = Path(args.trace).read_text(encoding="utf-8") if args.trace else None  
report, ledger_md = process_single_document(dpath.stem, declared_text, trace_text, work_dir, conn)  
export_ranked_csv(conn, args.csv)  
print("\n=== LEAN 4 VERIFICATION REPORT ===")  
print(json.dumps(report, indent=2))  
print("\n=== 1P WELFARE & RISK-TRANSFER LEDGER ===")  
print(ledger_md)  
return

parser.print_help()

if **name** == "**main**":  
main()

```

---

### 3. Usage Commands
* **1. Verify the Lean + SQLite + CSV stack immediately (zero API keys needed):**
  ```bash
  python compiler.py --dry-run
```

- **2. Audit a single speech/policy with automatic execution-trace lookup:**
    
    bash
    
    ```
    export OPENAI_API_KEY="your-key"
    export TAVILY_API_KEY="optional-search-key" # Falls back to DuckDuckGo Lite if omitted
    python compiler.py --declared speech.txt
    ```
    
    Use code with caution.
    
- **3. Batch-process a folder of documents overnight and rank by `risk_score`:**
    
    bash
    
    ```
    python compiler.py --batch-dir ./my_corpus --db ec_audits.db --csv ec_ranked_audits.csv
    ```
    
    Use code with caution.
    
    _(If a file `bill_a.txt` has a matching `bill_a.trace.txt` in the same folder, it uses your trace; otherwise, it fetches the trace automatically.)_

If you want to push this tool further once you run your first batch, let me know:

- Whether you want to add **custom domain prompts** to `QUERY_GEN_PROMPT` (e.g., tuned specifically for **SEC filings/corporate bylaws**, **clinical trials**, or **historical chronicles**)
- Or add a **comparative diff command** (`--compare docA docB`) that contrasts how two competing texts distribute risk across the same stakeholder positions