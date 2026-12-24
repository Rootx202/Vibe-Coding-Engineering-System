"""Project Intelligence & Mapping engine producing 10 evidence-based maps."""
import ast
import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Set
from .security_scanner import scan_paths

IGNORE_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".vibe", ".next"}


def iter_project_files(root: Path) -> List[Path]:
    files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for fn in sorted(filenames):
            path = Path(dirpath) / fn
            if not path.is_symlink():
                files.append(path)
    return files


def build_project_maps(project_root: Path, output_dir: Path = None) -> Dict[str, Any]:
    """Analyze real source code & config to build all 10 required maps."""
    t0 = time.perf_counter()
    files = iter_project_files(project_root)
    rel_files = [str(f.relative_to(project_root)) for f in files]

    # Tech stack & entrypoints
    tech_stack: List[str] = []
    entrypoints: List[str] = []
    deps: Dict[str, List[str]] = {"python": [], "node": []}
    for f in files:
        name = f.name
        if name == "package.json":
            tech_stack.append("Node.js/JS/TS")
            try:
                pkg = json.loads(f.read_text(encoding="utf-8", errors="replace"))
                deps["node"].extend(list(pkg.get("dependencies", {}).keys()))
            except Exception:
                pass
        elif name == "requirements.txt":
            tech_stack.append("Python")
            try:
                deps["python"].extend([l.strip() for l in f.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")])
            except Exception:
                pass
        elif name == "pyproject.toml":
            tech_stack.append("Python (pyproject)")
        if name in ("main.py", "app.py", "server.py", "index.ts", "index.js", "cli.py"):
            entrypoints.append(str(f.relative_to(project_root)))

    # AST analysis for Python files + regex for JS/TS
    imports_map: Dict[str, List[str]] = {}
    api_endpoints: List[Dict[str, Any]] = []
    db_tables: List[Dict[str, Any]] = []
    auth_components: List[Dict[str, Any]] = []
    data_flows: List[Dict[str, Any]] = []
    feature_to_code: Dict[str, List[str]] = {}
    test_files: List[str] = []
    source_files: List[str] = []
    layers: Dict[str, List[str]] = {"api": [], "service": [], "data": [], "auth": [], "tests": [], "config": [], "other": []}

    route_re = re.compile(r"@(?:app|router)\.(get|post|put|delete|patch)\(['\"]([^'\"]+)['\"]")
    sql_table_re = re.compile(r"(?i)(?:create\s+table|from|into|update)\s+([a-zA-Z_][a-zA-Z0-9_]*)")

    for f in files:
        rel = str(f.relative_to(project_root))
        low = rel.lower()
        if "test" in low:
            test_files.append(rel)
            layers["tests"].append(rel)
        elif any(k in low for k in ("route", "api", "endpoint", "controller", "app.py")):
            layers["api"].append(rel)
        elif any(k in low for k in ("auth", "login", "perm", "rbac", "security")):
            layers["auth"].append(rel)
        elif any(k in low for k in ("db", "model", "repo", "schema", "sql")):
            layers["data"].append(rel)
        elif any(k in low for k in ("service", "logic", "core")):
            layers["service"].append(rel)
        elif f.suffix in (".json", ".jsonc", ".toml", ".yaml", ".yml") or f.name.startswith(".env"):
            layers["config"].append(rel)
        else:
            layers["other"].append(rel)

        if f.suffix in (".py", ".js", ".ts", ".tsx", ".jsx") and "test" not in low:
            source_files.append(rel)

        if f.suffix == ".py":
            try:
                src = f.read_text(encoding="utf-8", errors="replace")
                tree = ast.parse(src, filename=rel)
                file_imports: List[str] = []
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            file_imports.append(alias.name)
                    elif isinstance(node, ast.ImportFrom) and node.module:
                        file_imports.append(node.module)
                    elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        feature_to_code.setdefault(node.name, []).append(f"{rel}:{node.lineno}")
                imports_map[rel] = sorted(set(file_imports))
            except Exception:
                imports_map[rel] = []
        else:
            src = ""
            if f.suffix in (".js", ".ts", ".sql", ".md"):
                try:
                    src = f.read_text(encoding="utf-8", errors="replace")
                except Exception:
                    pass

        if src:
            for m in route_re.finditer(src):
                api_endpoints.append({"method": m.group(1).upper(), "path": m.group(2), "file": rel, "confidence": "high"})
            for m in sql_table_re.finditer(src):
                tbl = m.group(1).lower()
                if tbl not in ("select", "where", "set", "values"):
                    db_tables.append({"table": tbl, "file": rel, "confidence": "medium"})
            if any(k in src.lower() for k in ("jwt", "oauth", "current_user", "require_auth", "check_permission", "is_admin", "password")):
                auth_components.append({"file": rel, "confidence": "medium"})
            if any(k in src.lower() for k in ("execute(", "query(", "return ", "json(")):
                data_flows.append({"source": rel, "kind": "handler-to-db-or-response", "confidence": "medium"})

    # Deduplicate tables
    seen_tbl: Set[str] = set()
    uniq_tables = []
    for t in db_tables:
        key = f"{t['table']}:{t['file']}"
        if key not in seen_tbl:
            seen_tbl.add(key)
            uniq_tables.append(t)

    # Security & Risk map
    findings = scan_paths(files, project_root)
    untested_sources = [sf for sf in source_files if not any(Path(sf).stem in tf for tf in test_files)]

    maps: Dict[str, Any] = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "project_root": str(project_root),
        "analysis_duration_ms": round((time.perf_counter() - t0) * 1000, 2),
        "project_structure_map": {
            "total_files": len(rel_files),
            "tech_stack": sorted(set(tech_stack)),
            "entrypoints": entrypoints,
            "files": rel_files[:200],
            "confidence": "high",
        },
        "architecture_map": {
            "layers": layers,
            "confidence": "medium",
            "unverified": ["Runtime dynamic dependency injection", "External cloud infrastructure topology"],
        },
        "dependency_map": {
            "internal_imports": imports_map,
            "external_dependencies": deps,
            "confidence": "high",
        },
        "data_flow_map": {
            "flows": data_flows,
            "confidence": "medium",
            "unverified": ["Runtime payload transformations across external services"],
        },
        "api_map": {
            "endpoints": api_endpoints,
            "confidence": "high" if api_endpoints else "low",
        },
        "database_map": {
            "tables_referenced": uniq_tables,
            "confidence": "medium",
        },
        "auth_authorization_map": {
            "components": auth_components,
            "confidence": "medium",
            "unverified": ["External IdP/IAM roles and production policy bindings"],
        },
        "feature_to_code_map": {
            "symbols": dict(list(feature_to_code.items())[:100]),
            "confidence": "high",
        },
        "test_coverage_map": {
            "test_files": test_files,
            "untested_source_files": untested_sources,
            "static_coverage_estimate": round((len(source_files) - len(untested_sources)) / max(1, len(source_files)), 2),
            "confidence": "medium",
        },
        "security_risk_map": {
            "total_findings": len(findings),
            "by_severity": {
                sev: sum(1 for f in findings if f.severity == sev)
                for sev in ("critical", "high", "medium", "low")
            },
            "findings": [f.to_dict() for f in findings],
            "confidence": "high",
        },
    }

    out_dir = output_dir or (project_root / ".vibe" / "maps")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "project_intelligence_map.json").write_text(json.dumps(maps, indent=2, ensure_ascii=False), encoding="utf-8")
    return maps
