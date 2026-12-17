# Lead response to the critic re-review (r2)

**Date:** 2026-12-17. **Re-review:** `reviews/critic-re-review.md` (independent, ec-critic, task-17).
**Status:** the re-review sign-off was **PUBLISH AFTER HUMAN LEGAL CHECK**, with P1–P4 mechanical fixes before posting. The lead applied P1–P4 after the re-review snapshot; this file records the changes and the new hashes. No publication has occurred.

## Applied after the re-review

- **P1 — dead 13 Nov link.** Replaced the 404 `m.thepaper.cn/newsDetail_forward_34470006` locator with the working 163.com reproduction of the same The Paper report: `https://m.163.com/dy/article_v5/LBL7NMOG0514R9P4.html` (HTTP 200, retrieved 17 Dec 2026; S57 note updated). The essay's 13 Nov link, payload source S57, sources.json, and kernel brief now use the working copy. S05 (Jiefang Daily, 14 Nov, "yesterday afternoon") remains the primary anchor.
- **P2 — thread post 10 length.** Post 10 rewritten to 257 raw characters with the 7-char `[ESSAY]` placeholder, so replacing it with a t.co URL (23 chars) yields 273 ≤ 280. Character table and publishing note updated; note now says EC Kernel 0.2.0 and that posts carry no links except the final essay URL.
- **P3 — doc/packet nits.** `examples/chen-jining/README.md`: schema 0.2; 2,596 body words; r1/r2 wording fixed; re-review linked. `brief.md`: 2,596 words; "case-team self-review". `notes.md`: "two outlets republishing the same report"; source range S01–S62. Self-review hash table refreshed to current files.
- **P4 — MHA wording.** Essay now says "MHA said she was not investigated for espionage" (matching the MHA release and payload S58), not "Singapore said its inquiry was not about espionage."
- **P5 (recommended, not applied):** MS7 evidence and SISO output status remain as reviewed; no payload change beyond the S57 locator. These are non-blocking evidence nits; noted for the next revision.
- **P6 (human gate, open):** human legal/editorial review of the Huang and Shuoyao passages; read WSJ original or keep the hedge; confirm Huang's current legal status; replace `[ESSAY]` with the live Substack URL; re-run verify if payload changes; confirm report copy.

## Frozen-state verification after P1–P4

```
python -m unittest discover -s tests          → 300 tests, OK
python -m ec_kernel verify --payload "examples\chen-jining\payload.json" --format text
  → EC Kernel 0.2.0; schema valid (0.2); structural status: clean
    0 hard errors; 0 soft warnings; 81 gaps (27 static + 54 case)
    15 holons; 11 events; 1 closure; 13 open + 2 dormant; 108 mode steps (16 load-bearing, 0 unsourced)
```

## Current hashes (SHA-256)

| File | Bytes | SHA-256 |
|---|---|---|
| `examples/chen-jining/essay.md` | 21,358 | `2746A2726843355F60FD46E909C462359D4B872369F921D29A80341E0949B6DB` |
| `examples/chen-jining/payload.json` | 156,015 | `976155248988ADBEA9E62AA37FA67B6011EA8CF38860915EEB6C0A44C6A5EF42` |
| `examples/chen-jining/verify_result.json` | 42,814 | `4CA977D5ED3033399D81D85BAD156CA0707E302D8146E4505ECDF05643FDACA6` |
| `examples/chen-jining/thread.md` | 4,811 | `6F9B686377A39A970EE2B654F7358E1FADC19C04904122199B9B6EE1550881D7` |
| `examples/chen-jining/sources.json` | 83,792 | `CEAA4FD5E35AF5918A9536D5AB915B81EBC32B7F0784DA3095C2C7292CFAE53C` |
| `examples/chen-jining/README.md` | 12,342 | `E322DE141E1B7C1533C889DDAD783BCC5B21BB5DEEB847128CD035FACACA1BE0` |
| `examples/chen-jining/brief.md` | 9,197 | `1580DA7C405A8B822B297693E107C4D852FD814A8CC852EBE9D4AC0FFC6C18FC` |
| `examples/chen-jining/notes.md` | 61,033 | `B3D35590EEE3DDD425E88FE155B587E801239F462330CEB5B23994EFDAC48C94` |
| `EC Kernel/reports/chen-jining.md` | 21,358 | `2746A2726843355F60FD46E909C462359D4B872369F921D29A80341E0949B6DB` |

The re-review was performed on the r2 snapshot before P1–P4; P1–P4 are mechanical and verified, but no second independent critic pass was commissioned after them. The human legal/editorial gate remains the publication condition.
