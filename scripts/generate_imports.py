#!/usr/bin/env python3
"""Generate Terraform imports.tf and terraform.tfvars from live GitHub repos and rulesets.

Uses the authenticated `gh` CLI (no external Python packages required).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent


def run_gh_json(args: list[str], *, allow_error: bool = False) -> Any:
    """Run a `gh` CLI command and parse JSON stdout."""
    proc = subprocess.run(
        ["gh", *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        if allow_error:
            return None
        raise RuntimeError(
            f"gh command failed ({proc.returncode}): gh {' '.join(args)}\n{proc.stderr.strip()}"
        )
    return json.loads(proc.stdout) if proc.stdout.strip() else None


def hcl_string(value: str) -> str:
    """Render a string safely as an HCL double-quoted literal."""
    return json.dumps(value, ensure_ascii=False)


def hcl_string_list(values: list[str]) -> str:
    """Render a list of strings as an HCL list literal."""
    if not values:
        return "[]"
    return "[" + ", ".join(hcl_string(v) for v in values) + "]"


def fetch_repositories(owner: str, *, include_forks: bool, include_archived: bool) -> list[dict[str, Any]]:
    """List repositories owned by `owner` using `gh repo list` plus full metadata."""
    listing = run_gh_json(
        [
            "repo",
            "list",
            owner,
            "--limit",
            "200",
            "--json",
            "name,isFork,isArchived,isPrivate,description,repositoryTopics",
        ]
    )
    repos: list[dict[str, Any]] = []
    for item in listing or []:
        if item.get("isFork") and not include_forks:
            continue
        if item.get("isArchived") and not include_archived:
            continue

        name = item["name"]
        details = run_gh_json(["api", f"repos/{owner}/{name}"])
        if not details:
            continue

        raw_topics = item.get("repositoryTopics") or []
        topics = sorted(
            t["name"] for t in raw_topics if isinstance(t, dict) and t.get("name")
        )

        is_private = bool(details.get("private", False))
        rulesets_summary = run_gh_json(
            ["api", f"repos/{owner}/{name}/rulesets"],
            allow_error=is_private,
        )

        selected_ruleset: dict[str, Any] | None = None
        if isinstance(rulesets_summary, list):
            for rs in rulesets_summary:
                if rs.get("target") == "branch" and rs.get("enforcement") == "active":
                    full_rs = run_gh_json(
                        ["api", f"repos/{owner}/{name}/rulesets/{rs['id']}"],
                        allow_error=True,
                    )
                    if isinstance(full_rs, dict):
                        selected_ruleset = full_rs
                        break

        status_checks: list[str] = []
        approvals = 0
        strict_checks = True
        conv_resolution = True
        linear_history = True
        dismiss_stale = True
        ruleset_id: int | None = None

        if selected_ruleset is not None:
            ruleset_id = int(selected_ruleset["id"])
            for rule in selected_ruleset.get("rules") or []:
                rtype = rule.get("type")
                params = rule.get("parameters") or {}
                if rtype == "pull_request":
                    approvals = int(params.get("required_approving_review_count", 0))
                    dismiss_stale = bool(params.get("dismiss_stale_reviews_on_push", True))
                    conv_resolution = bool(params.get("required_review_thread_resolution", True))
                elif rtype == "required_status_checks":
                    strict_checks = bool(params.get("strict_required_status_checks_policy", True))
                    status_checks = [
                        c["context"]
                        for c in (params.get("required_status_checks") or [])
                        if isinstance(c, dict) and c.get("context")
                    ]
                elif rtype == "required_linear_history":
                    linear_history = True
            has_linear_rule = any(
                r.get("type") == "required_linear_history"
                for r in (selected_ruleset.get("rules") or [])
            )
            if not has_linear_rule:
                linear_history = False

        repos.append(
            {
                "name": name,
                "description": details.get("description") or "",
                "visibility": "private" if is_private else "public",
                "has_issues": bool(details.get("has_issues", True)),
                "has_wiki": bool(details.get("has_wiki", False)),
                "has_projects": bool(details.get("has_projects", False)),
                "allow_squash_merge": bool(details.get("allow_squash_merge", True)),
                "allow_merge_commit": bool(details.get("allow_merge_commit", False)),
                "allow_rebase_merge": bool(details.get("allow_rebase_merge", False)),
                "delete_branch_on_merge": bool(details.get("delete_branch_on_merge", True)),
                "topics": topics,
                "ruleset_id": ruleset_id,
                "enable_ruleset": ruleset_id is not None,
                "required_approving_review_count": approvals,
                "required_status_checks": status_checks,
                "strict_required_status_checks": strict_checks,
                "require_conversation_resolution": conv_resolution,
                "require_linear_history": linear_history,
                "dismiss_stale_reviews_on_push": dismiss_stale,
            }
        )

    repos.sort(key=lambda r: r["name"].lower())
    return repos


def render_imports_tf(repos: list[dict[str, Any]]) -> str:
    """Render declarative Terraform import blocks for repositories and rulesets."""
    lines = [
        "# Generated by scripts/generate_imports.py — declarative imports for existing GitHub resources.",
        '# Ruleset ID format: "<repository_name>:<ruleset_id>"',
        "",
    ]
    for repo in repos:
        name = repo["name"]
        key = hcl_string(name)
        lines.extend(
            [
                "import {",
                f"  to = module.repository[{key}].github_repository.this",
                f"  id = {hcl_string(name)}",
                "}",
                "",
                "import {",
                f"  to = module.repository[{key}].github_repository_vulnerability_alerts.this",
                f"  id = {hcl_string(name)}",
                "}",
                "",
            ]
        )
        if repo["ruleset_id"] is not None:
            target_id = f"{name}:{repo['ruleset_id']}"
            lines.extend(
                [
                    "import {",
                    f"  to = module.repository[{key}].github_repository_ruleset.default_branch[0]",
                    f"  id = {hcl_string(target_id)}",
                    "}",
                    "",
                ]
            )
    return "\n".join(lines).rstrip() + "\n"


def render_tfvars(owner: str, repos: list[dict[str, Any]]) -> str:
    """Render terraform.tfvars matching live GitHub repository and ruleset settings."""
    lines = [
        f"github_owner = {hcl_string(owner)}",
        "",
        "repositories = {",
    ]
    for repo in repos:
        key = hcl_string(repo["name"])
        lines.append(f"  {key} = {{")
        if repo["description"]:
            lines.append(f"    description = {hcl_string(repo['description'])}")
        lines.append(f"    visibility  = {hcl_string(repo['visibility'])}")

        if repo["has_issues"] is not True:
            lines.append(f"    has_issues = {str(repo['has_issues']).lower()}")
        if repo["has_wiki"] is not False:
            lines.append(f"    has_wiki = {str(repo['has_wiki']).lower()}")
        if repo["has_projects"] is not False:
            lines.append(f"    has_projects = {str(repo['has_projects']).lower()}")

        if repo["topics"]:
            lines.append(f"    topics = {hcl_string_list(repo['topics'])}")

        if not repo["allow_squash_merge"]:
            lines.append("    allow_squash_merge = false")
        if repo["allow_merge_commit"]:
            lines.append("    allow_merge_commit = true")
        if repo["allow_rebase_merge"]:
            lines.append("    allow_rebase_merge = true")
        if not repo["delete_branch_on_merge"]:
            lines.append("    delete_branch_on_merge = false")

        if not repo["enable_ruleset"]:
            if repo["visibility"] == "private":
                lines.append(
                    "    enable_ruleset = false # Requires GitHub Pro for private repos on personal accounts."
                )
            else:
                lines.append("    enable_ruleset = false")
        else:
            if repo["required_approving_review_count"] != 0:
                lines.append(
                    f"    required_approving_review_count = {repo['required_approving_review_count']}"
                )
            if repo["required_status_checks"]:
                lines.append(
                    f"    required_status_checks = {hcl_string_list(repo['required_status_checks'])}"
                )
            if not repo["strict_required_status_checks"]:
                lines.append("    strict_required_status_checks = false")
            if not repo["require_conversation_resolution"]:
                lines.append("    require_conversation_resolution = false")
            if not repo["require_linear_history"]:
                lines.append("    require_linear_history = false")
            if not repo["dismiss_stale_reviews_on_push"]:
                lines.append("    dismiss_stale_reviews_on_push = false")

        lines.append("  }")
        lines.append("")

    if lines[-1] == "":
        lines.pop()
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fetch GitHub repository & ruleset IDs and generate imports.tf + terraform.tfvars."
    )
    parser.add_argument("--owner", required=True, help="GitHub username or organization.")
    parser.add_argument(
        "--imports-out",
        type=Path,
        default=REPO_ROOT / "imports.tf",
        help="Output path for generated imports.tf (default: ./imports.tf).",
    )
    parser.add_argument(
        "--tfvars-out",
        type=Path,
        default=REPO_ROOT / "terraform.tfvars",
        help="Output path for generated terraform.tfvars (default: ./terraform.tfvars).",
    )
    parser.add_argument(
        "--include-forks",
        action="store_true",
        help="Include forked repositories.",
    )
    parser.add_argument(
        "--include-archived",
        action="store_true",
        help="Include archived repositories.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print summary without writing files.",
    )
    args = parser.parse_args(argv)

    repos = fetch_repositories(
        args.owner,
        include_forks=args.include_forks,
        include_archived=args.include_archived,
    )
    imports_content = render_imports_tf(repos)
    tfvars_content = render_tfvars(args.owner, repos)

    ruleset_count = sum(1 for r in repos if r["ruleset_id"] is not None)
    print(f"Found {len(repos)} repository(ies), {ruleset_count} active branch ruleset(s).")
    for r in repos:
        rs_label = str(r["ruleset_id"]) if r["ruleset_id"] is not None else "none"
        checks_label = ",".join(r["required_status_checks"]) or "-"
        print(f"  - {r['name']} ({r['visibility']}, ruleset={rs_label}, checks={checks_label})")

    if args.dry_run:
        return 0

    args.imports_out.write_text(imports_content, encoding="utf-8")
    args.tfvars_out.write_text(tfvars_content, encoding="utf-8")
    print(f"Wrote {args.imports_out}")
    print(f"Wrote {args.tfvars_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
