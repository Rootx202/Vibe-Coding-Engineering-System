# Test & Benchmark Report (Real Measured Results)

**English** | [العربية](TEST_AND_BENCHMARK_REPORT.ar.md)

The recorded snapshot in `docs/BENCHMARK_RESULTS.json` was produced by running `python3 tests/test_system.py --write-report` on **2026-12-25** against one intentionally vulnerable fixture and one small clean fixture. The metrics are measurements of those fixtures only; they are not estimates of detection or false-positive rates across real projects. Re-run with `--write-report` only when intentionally refreshing the checked-in snapshot.

### Functional Verification

| Test Case                                | Status     |
| :--------------------------------------- | :--------- |
| All 29 skills valid & bounded            | **Passed** |
| Smart skill router accuracy              | **Passed** |
| Antigravity CLI hooks & fail-closed gate | **Passed** |
| OpenCode V2 plugin bridge                | **Passed** |
| Project Intelligence Mapping (10 maps)   | **Passed** |
| Vulnerable fixture detection             | **Passed** |
| Clean fixture FP & incremental cache     | **Passed** |

### Measured Performance & Quality Metrics

| Metric                                                              | Measured Value                              |
| :------------------------------------------------------------------ | :------------------------------------------ |
| Known-category match on vulnerable fixture (10 expected categories) | **100%** (10/10)                            |
| Expected categories missed in that fixture                          | **0**                                       |
| Findings on the single clean fixture                                | **0**                                       |
| Total Findings (vulnerable fixture)                                 | **14**                                      |
| Skill Index Footprint (all 29 descriptions)                         | **~1068 tokens** (~5.3% of 20k budget)      |
| Router Token Savings (top 4 vs all 29)                              | **86%**                                     |
| Average Hook Execution Time                                         | **74.72 ms**                                |
| Project Intelligence Map Generation Time (10 maps)                  | **6.93 ms**                                 |
| Validation Time (uncached → cached)                                 | **1.73 ms → 0.95 ms** (cache hit: **True**) |

### Honest Scope Notes
- Unit tests cover policies, maps, and hooks with synthetic payloads and do not necessarily run a full session inside each host; OpenCode config parsing and live plugin loading were verified on OpenCode v2.6.7, while a full live Antigravity session still needs confirmation on the user's machine.
- Antigravity safety gates guard internal errors; host-level execution failures (missing Python or timeout) remain fail-open by platform design.
