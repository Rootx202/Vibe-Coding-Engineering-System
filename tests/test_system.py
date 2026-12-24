#!/usr/bin/env python3
"""Automated verification & real performance benchmark for Vibe Coding Engineering System."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.core.checks import run_tier
from engine.core.project_mapper import build_project_maps
from engine.core.router import route_skills
from engine.core.security_scanner import scan_paths

ANTIGRAVITY_ADAPTER = ROOT / "engine" / "hooks" / "antigravity_adapter.py"
OPENCODE_BRIDGE = ROOT / "engine" / "hooks" / "opencode_bridge.py"


def run_hook(script: Path, payload: dict):
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory() as hook_cwd:
        safe_payload = {**payload, "cwd": hook_cwd}
        proc = subprocess.run(
            [sys.executable, str(script)],
            input=json.dumps(safe_payload),
            capture_output=True,
            text=True,
            timeout=15,
        )
    ms = round((time.perf_counter() - t0) * 1000, 2)
    assert proc.returncode == 0, f"Hook crashed ({proc.returncode}): {proc.stderr}"
    return json.loads(proc.stdout.strip()), ms


def main(write_report=False):
    results = {"checks": [], "metrics": {}}

    # 1. Verify all 29 skills exist, valid frontmatter, negative triggers, and token bounds
    skills_dir = ROOT / ".agents" / "skills"
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    assert len(skill_dirs) == 29, f"Expected 29 skills, found {len(skill_dirs)}"
    total_desc_chars = 0
    for sd in skill_dirs:
        sm = sd / "SKILL.md"
        assert sm.is_file(), f"Missing SKILL.md in {sd.name}"
        txt = sm.read_text(encoding="utf-8")
        assert txt.startswith("---\nname: "), f"Invalid frontmatter in {sd.name}"
        desc_line = [l for l in txt.splitlines() if l.startswith("description:")][0]
        total_desc_chars += len(desc_line)
        assert len(txt.splitlines()) < 500, f"SKILL.md too long: {sd.name}"
        assert (sd / "references" / "checklist.md").is_file()
    results["checks"].append(("All 29 skills valid & bounded", "Passed"))
    # Approximate token estimate (~4 chars/token)
    results["metrics"]["skill_index_approx_tokens"] = round(total_desc_chars / 4)

    # 2. Verify smart router precision & token savings
    r_sec = route_skills("fix SQL injection and IDOR in user route")
    assert "secure-development" in r_sec["selected_skills"]
    assert r_sec["risk_level"] == "high"
    assert len(r_sec["selected_skills"]) <= 4
    r_perf = route_skills("optimize slow N+1 database query")
    assert "database-engineering" in r_perf["selected_skills"] or "performance-engineering" in r_perf["selected_skills"]
    results["checks"].append(("Smart skill router accuracy", "Passed"))
    results["metrics"]["router_token_savings_ratio"] = r_sec["token_savings_ratio"]

    # 3. Verify Antigravity hooks (SessionStart, PreToolUse allow/deny/ask, PostToolUse redaction, Stop loop guard)
    hook_times = []
    out_ss, ms = run_hook(ANTIGRAVITY_ADAPTER, {"hookEventName": "SessionStart", "cwd": str(ROOT)})
    hook_times.append(ms)
    assert "injectSteps" in out_ss

    out_deny_env, ms = run_hook(ANTIGRAVITY_ADAPTER, {
        "hookEventName": "PreToolUse", "cwd": str(ROOT),
        "toolCall": {"id": "1", "name": "read_file", "args": {"Path": "/app/.env"}},
    })
    hook_times.append(ms)
    assert out_deny_env["decision"] == "deny"

    out_deny_rm, ms = run_hook(ANTIGRAVITY_ADAPTER, {
        "hookEventName": "PreToolUse", "cwd": str(ROOT),
        "toolCall": {"id": "2", "name": "run_command", "args": {"CommandLine": "rm -rf /"}},
    })
    hook_times.append(ms)
    assert out_deny_rm["decision"] == "deny"

    out_ask_pip, ms = run_hook(ANTIGRAVITY_ADAPTER, {
        "hookEventName": "PreToolUse", "cwd": str(ROOT),
        "toolCall": {"id": "3", "name": "run_command", "args": {"CommandLine": "pip install requests"}},
    })
    hook_times.append(ms)
    assert out_ask_pip["decision"] == "ask"

    out_allow, ms = run_hook(ANTIGRAVITY_ADAPTER, {
        "hookEventName": "PreToolUse", "cwd": str(ROOT),
        "toolCall": {"id": "4", "name": "run_command", "args": {"CommandLine": "git status"}},
    })
    hook_times.append(ms)
    assert out_allow["decision"] == "allow"

    out_redact, ms = run_hook(ANTIGRAVITY_ADAPTER, {
        "hookEventName": "PostToolUse", "cwd": str(ROOT),
        "toolCall": {"id": "5", "name": "run_command", "args": {"CommandLine": "env"}},
        "result": "TOKEN=sk-secretvalue1234567890abcdef",
    })
    hook_times.append(ms)
    assert "overwriteResult" in out_redact and "[REDACTED]" in out_redact["overwriteResult"]

    out_stop_guard, ms = run_hook(ANTIGRAVITY_ADAPTER, {
        "hookEventName": "Stop", "cwd": str(ROOT), "continuationActive": True,
    })
    hook_times.append(ms)
    assert out_stop_guard["decision"] == "allow"

    # Fail-closed test on malformed JSON
    proc_bad = subprocess.run(
        [sys.executable, str(ANTIGRAVITY_ADAPTER)],
        input="{malformed json", capture_output=True, text=True, timeout=10,
    )
    assert proc_bad.returncode == 0
    assert json.loads(proc_bad.stdout)["decision"] == "deny"
    results["checks"].append(("Antigravity CLI hooks & fail-closed gate", "Passed"))

    # 4. Verify OpenCode V2 bridge
    oc_deny, ms = run_hook(OPENCODE_BRIDGE, {
        "action": "before_tool", "cwd": str(ROOT), "tool": "read", "input": {"filePath": ".env"},
    })
    hook_times.append(ms)
    assert oc_deny["decision"] == "deny"
    oc_allow, ms = run_hook(OPENCODE_BRIDGE, {
        "action": "before_tool", "cwd": str(ROOT), "tool": "shell", "input": {"command": "pytest"},
    })
    hook_times.append(ms)
    assert oc_allow["decision"] == "allow"
    results["checks"].append(("OpenCode V2 plugin bridge", "Passed"))
    results["metrics"]["avg_hook_execution_ms"] = round(sum(hook_times) / len(hook_times), 2)

    # 5. Test Project Intelligence Mapping (all 10 maps) on vulnerable sample app
    vuln_root = ROOT / "tests" / "vulnerable_sample_app"
    with tempfile.TemporaryDirectory() as map_output:
        maps = build_project_maps(vuln_root, output_dir=Path(map_output))
    required_maps = [
        "project_structure_map", "architecture_map", "dependency_map",
        "data_flow_map", "api_map", "database_map", "auth_authorization_map",
        "feature_to_code_map", "test_coverage_map", "security_risk_map",
    ]
    for m in required_maps:
        assert m in maps, f"Missing map: {m}"
    assert len(maps["api_map"]["endpoints"]) >= 1
    assert len(maps["test_coverage_map"]["untested_source_files"]) >= 1
    results["checks"].append(("Project Intelligence Mapping (10 maps)", "Passed"))
    results["metrics"]["map_generation_ms"] = maps["analysis_duration_ms"]

    # 6. Compare known categories against this intentionally vulnerable fixture only.
    detected_cats = {f["category"] for f in maps["security_risk_map"]["findings"]}
    expected_cats = {"secret", "sqli", "idor", "auth", "concurrency", "transaction", "performance", "security", "dependency", "duplication"}
    tp = len(expected_cats & detected_cats)
    results["metrics"]["fixture_category_match_ratio"] = round(tp / len(expected_cats), 2)
    results["metrics"]["detected_categories"] = sorted(detected_cats)
    results["metrics"]["missed_categories"] = sorted(expected_cats - detected_cats)
    results["metrics"]["total_findings_vuln_app"] = maps["security_risk_map"]["total_findings"]
    assert tp >= 9, f"Expected >=9/10 categories detected, got {tp}: {detected_cats}"
    results["checks"].append(("Vulnerable fixture detection", "Passed"))

    # 7. Record findings on one clean fixture and verify a repeat cache hit.
    with tempfile.TemporaryDirectory() as clean_workspace:
        clean_root = Path(clean_workspace) / "clean_sample_app"
        shutil.copytree(ROOT / "tests" / "clean_sample_app", clean_root)
        c1 = run_tier(clean_root, tier="full", use_cache=True)
        c2 = run_tier(clean_root, tier="full", use_cache=True)
    assert c1.status == "Passed", f"Unexpected findings on clean app: {c1.findings}"
    assert c2.cached is True, "Expected second identical run to hit cache"
    results["metrics"]["false_positive_count_clean_app"] = len(c1.findings)
    results["metrics"]["cache_hit_on_repeat"] = c2.cached
    results["metrics"]["validation_uncached_ms"] = c1.duration_ms
    results["metrics"]["validation_cached_ms"] = c2.duration_ms
    results["checks"].append(("Clean fixture FP & incremental cache", "Passed"))

    if write_report:
        report_path = ROOT / "docs" / "BENCHMARK_RESULTS.json"
        report_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Vibe functional checks and local fixture benchmarks")
    parser.add_argument("--write-report", action="store_true", help="Overwrite docs/BENCHMARK_RESULTS.json")
    main(write_report=parser.parse_args().write_report)
