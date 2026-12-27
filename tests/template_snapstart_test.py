"""
Contract tests for how template.yaml publishes lambda-web.

Deploy versioning depends on three settings on LambdaWebFunction: SnapStart on
published versions, AutoPublishAlias `live` (so each deploy publishes a new
version and moves the alias), and VersionDeletionPolicy Delete (so superseded
versions and their snapshots do not pile up). Removing any of them silently
changes cold-start and versioning behavior, so these tests pin them, and also
pin that lambda-resize stays off SnapStart until it is measured and enabled.
"""
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def resource_properties(name):
    template = yaml.load(  # noqa: S506 - local trusted CloudFormation source
        (PROJECT_ROOT / "template.yaml").read_text(encoding="utf-8"),
        Loader=yaml.BaseLoader,
    )
    return template["Resources"][name]["Properties"]


def test_lambda_web_snapstart_on_published_versions():
    assert resource_properties("LambdaWebFunction")["SnapStart"] == {"ApplyOn": "PublishedVersions"}


def test_lambda_web_publishes_live_alias_each_deploy():
    props = resource_properties("LambdaWebFunction")
    assert props["AutoPublishAlias"] == "live"
    assert props["AutoPublishAliasAllProperties"] == "true"


def test_lambda_web_deletes_superseded_versions():
    assert resource_properties("LambdaWebFunction")["VersionDeletionPolicy"] == "Delete"


def test_lambda_resize_does_not_use_snapstart():
    assert "SnapStart" not in resource_properties("LambdaResizeFunction")
