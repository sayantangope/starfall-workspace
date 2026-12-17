#!/usr/bin/env python3
"""Starfall infrastructure.

Deploy order:
  1. cdk deploy StarfallFoundation   (ECR, CodeArtifact, artifact bucket, GitHub OIDC roles)
  2. tag releases in starfall-engine / starfall-api / starfall-web
  3. cdk deploy --all                 (uses the versions pinned in versions.json)
Use `-c deploy_app=false` to synth only the foundation before any images exist.
"""
import json
from pathlib import Path

import aws_cdk as cdk

from stacks.api_stack import ApiStack
from stacks.compute_stack import ComputeStack
from stacks.data_stack import DataStack
from stacks.foundation_stack import FoundationStack
from stacks.web_stack import WebStack

app = cdk.App()
versions = json.loads(Path(__file__).with_name("versions.json").read_text())
org = app.node.try_get_context("github_org")
deploy_app = str(app.node.try_get_context("deploy_app")).lower() == "true"

foundation = FoundationStack(app, "StarfallFoundation", github_org=org)

if deploy_app:
    data = DataStack(app, "StarfallData")
    compute = ComputeStack(app, "StarfallCompute", data=data, foundation=foundation,
                           engine_tag=versions["engine"], api_tag=versions["api"])
    api = ApiStack(app, "StarfallApi", data=data, compute=compute, foundation=foundation,
                   api_tag=versions["api"])
    WebStack(app, "StarfallWeb", foundation=foundation, web_version=versions["web"])

cdk.Tags.of(app).add("project", "starfall")
app.synth()
