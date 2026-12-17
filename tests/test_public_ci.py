# Copyright The Orca Authors
# SPDX-License-Identifier: Apache-2.0

import re
from pathlib import Path

import yaml

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"


def test_public_ci_is_read_only() -> None:
    assert sorted(p.name for p in WORKFLOWS.iterdir()) == ["ci.yml"]
    text = (WORKFLOWS / "ci.yml").read_text()
    workflow = yaml.load(text, Loader=yaml.BaseLoader)
    assert set(workflow["on"]) == {"pull_request", "push"}
    assert workflow["on"]["push"] == {"branches": ["main"]}
    assert not re.search(r"\b(secrets|vars)\b", text, re.IGNORECASE)
    assert workflow["permissions"] == {"contents": "read"}
    assert {"lint", "test", "build", "tls"} <= set(workflow["jobs"])
    assert re.fullmatch(r"python:3\.14-trixie@sha256:[a-f0-9]{64}", workflow["jobs"]["tls"]["container"])
    for job in workflow["jobs"].values():
        assert "environment" not in job
        assert "permissions" not in job
        assert job["runs-on"] == "ubuntu-latest"
        assert int(job["timeout-minutes"]) > 0
        for step in job["steps"]:
            if "uses" in step:
                assert re.fullmatch(r"[^@]+@[0-9a-f]{40}", step["uses"])
                if step["uses"].startswith("actions/checkout@"):
                    assert step["with"]["persist-credentials"] == "false"
