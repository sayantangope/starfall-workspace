from aws_cdk import CfnOutput, RemovalPolicy, Stack
from aws_cdk import aws_cloudfront as cf
from aws_cdk import aws_cloudfront_origins as origins
from aws_cdk import aws_s3 as s3
from aws_cdk import aws_s3_deployment as s3deploy
from constructs import Construct


class WebStack(Stack):
    def __init__(self, scope: Construct, cid: str, *, foundation, web_version: str, **kw):
        super().__init__(scope, cid, **kw)
        site = s3.Bucket(self, "Site", block_public_access=s3.BlockPublicAccess.BLOCK_ALL, enforce_ssl=True,
                         removal_policy=RemovalPolicy.DESTROY, auto_delete_objects=True)
        dist = cf.Distribution(
            self, "Cdn", default_root_object="index.html",
            default_behavior=cf.BehaviorOptions(
                origin=origins.S3BucketOrigin.with_origin_access_control(site),
                viewer_protocol_policy=cf.ViewerProtocolPolicy.REDIRECT_TO_HTTPS))
        # starfall-web's release uploads web/<version>.zip to the artifacts bucket
        s3deploy.BucketDeployment(
            self, "Deploy", destination_bucket=site, distribution=dist, distribution_paths=["/*"],
            sources=[s3deploy.Source.bucket(foundation.artifacts, f"web/{web_version}.zip")])
        CfnOutput(self, "SiteUrl", value=f"https://{dist.distribution_domain_name}")
