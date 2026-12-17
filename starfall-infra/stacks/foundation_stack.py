"""Things the four repos need before anything else can deploy."""
from aws_cdk import RemovalPolicy, Stack
from aws_cdk import aws_codeartifact as ca
from aws_cdk import aws_ecr as ecr
from aws_cdk import aws_iam as iam
from aws_cdk import aws_s3 as s3
from constructs import Construct


class FoundationStack(Stack):
    def __init__(self, scope: Construct, cid: str, *, github_org: str, **kw):
        super().__init__(scope, cid, **kw)

        self.engine_repo = ecr.Repository(self, "EngineRepo", repository_name="starfall-engine",
                                          removal_policy=RemovalPolicy.DESTROY, empty_on_delete=True)
        self.api_repo = ecr.Repository(self, "ApiRepo", repository_name="starfall-api",
                                       removal_policy=RemovalPolicy.DESTROY, empty_on_delete=True)

        domain = ca.CfnDomain(self, "CaDomain", domain_name="starfall")
        pypi = ca.CfnRepository(self, "PyPiUpstream", domain_name="starfall", repository_name="pypi-store",
                                external_connections=["public:pypi"])
        python = ca.CfnRepository(self, "PythonRepo", domain_name="starfall", repository_name="python",
                                  upstreams=["pypi-store"])
        pypi.node.add_dependency(domain)
        python.node.add_dependency(pypi)

        self.artifacts = s3.Bucket(self, "Artifacts", block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
                                   enforce_ssl=True, versioned=True,
                                   removal_policy=RemovalPolicy.DESTROY, auto_delete_objects=True)

        provider = iam.OpenIdConnectProvider(self, "GitHubOidc",
                                             url="https://token.actions.githubusercontent.com",
                                             client_ids=["sts.amazonaws.com"])

        def gh_role(name: str, repo: str) -> iam.Role:
            return iam.Role(self, name, assumed_by=iam.WebIdentityPrincipal(
                provider.open_id_connect_provider_arn,
                conditions={
                    "StringEquals": {"token.actions.githubusercontent.com:aud": "sts.amazonaws.com"},
                    "StringLike": {"token.actions.githubusercontent.com:sub": f"repo:{github_org}/{repo}:*"},
                }))

        engine_role = gh_role("EngineReleaseRole", "starfall-engine")
        api_role = gh_role("ApiReleaseRole", "starfall-api")
        web_role = gh_role("WebReleaseRole", "starfall-web")
        self.infra_role = gh_role("InfraDeployRole", "starfall-infra")

        for role in (engine_role, api_role):
            role.add_to_policy(iam.PolicyStatement(
                actions=["codeartifact:*", "sts:GetServiceBearerToken"], resources=["*"]))
        self.engine_repo.grant_pull_push(engine_role)
        self.api_repo.grant_pull_push(api_role)
        for role in (engine_role, api_role):
            role.add_to_policy(iam.PolicyStatement(actions=["ecr:GetAuthorizationToken"], resources=["*"]))
        self.artifacts.grant_read_write(web_role)
        self.infra_role.add_to_policy(iam.PolicyStatement(
            actions=["sts:AssumeRole"], resources=[f"arn:aws:iam::{self.account}:role/cdk-*"]))
