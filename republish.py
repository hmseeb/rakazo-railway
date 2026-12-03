#!/usr/bin/env python3
"""Mints a brand-new template from a saved serializedConfig, with fresh UUIDs.

Why (2026-12-04): test deploys made from the published template counted
against its stats (7 projects, 1 active, health 50). The fix was a fresh
template whose public stats never see a test deploy: test from a throwaway
DRAFT made by this script, then mint the public one the same way.

Every service and volume UUID is replaced (the server rejects reused ones with
"ID collision"). In this config each UUID appears as a service key and as that
service's volumeMounts key; references are name-based (${{Postgres.X}}), so a
plain string swap is complete.

Usage: republish.py <saved-config.json> <name> [--out new-config.json]
Prints the new template id. Nothing is published here; see publish.py.
"""
import json
import pathlib
import re
import sys
import uuid

sys.path.insert(0, str(pathlib.Path("~/.claude/skills/create-template-for-railway/scripts").expanduser()))
import rw  # noqa: E402

WORKSPACE = "fc4796db-2c6c-4354-a564-d4a1d900af53"  # Auromations
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"


def fresh(config):
    text = json.dumps(config)
    for old in set(re.findall(UUID, text)):
        text = text.replace(old, str(uuid.uuid4()))
    return json.loads(text)


def main():
    src, name = sys.argv[1], sys.argv[2]
    config = fresh(json.loads(pathlib.Path(src).read_text()))
    tid = str(uuid.uuid4())
    rw.gql(
        """mutation($id: String!, $input: TemplateUpsertConfigInput!) {
             templateUpsertConfig(id: $id, input: $input) { id code }
           }""",
        {"id": tid, "input": {"name": name, "workspaceId": WORKSPACE,
                              "serializedConfig": config, "canvasConfig": {}}},
        internal=True,
    )
    back = rw.gql("query($id: String!) { template(id: $id) { id code name status serializedConfig } }",
                  {"id": tid})["template"]
    ok = back["serializedConfig"] == config
    print(json.dumps({"id": tid, "code": back["code"], "name": back["name"], "status": back["status"],
                      "readback": "identical" if ok else "MISMATCH"}))
    if "--out" in sys.argv:
        pathlib.Path(sys.argv[sys.argv.index("--out") + 1]).write_text(json.dumps(config, indent=2))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
