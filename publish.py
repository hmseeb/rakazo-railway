#!/usr/bin/env python3
"""Publishes the template to the marketplace. Runs exactly once: the slug is
minted from the name here and never follows a later rename, and republishing an
already-published template mints an ugly suffixed slug."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path("~/.claude/skills/create-template-for-railway/scripts").expanduser()))
import rw  # noqa: E402

TEMPLATE_ID = "6a608432-0467-4844-9bf6-0a742afc2103"
WORKSPACE = "fc4796db-2c6c-4354-a564-d4a1d900af53"  # Auromations
# 75 characters is the hard limit and Railway truncates silently past it. This
# is the field marketplace search actually reads, so the keywords live here
# rather than in the name, where they would only cost a worse permanent URL.
ICON = "https://raw.githubusercontent.com/elie222/rakazo/v0.1.6/apps/web/public/favicon.svg"
DESCRIPTION = "Grok Bot alternative: persistent AI teammates with memory and routines"
README = (pathlib.Path(__file__).parent / "TEMPLATE_OVERVIEW.md").read_text()
assert len(DESCRIPTION) <= 75, len(DESCRIPTION)

published = rw.gql(
    """mutation($id: String!, $input: TemplatePublishInput!) {
         templatePublish(id: $id, input: $input) { id code isApproved }
       }""",
    {"id": TEMPLATE_ID,
     "input": {"category": "AI/ML", "description": DESCRIPTION, "image": ICON, "readme": README, "workspaceId": WORKSPACE}},
)["templatePublish"]
print(published)
print(f"https://railway.com/deploy/{published['code']}")
