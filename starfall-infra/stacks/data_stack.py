from aws_cdk import RemovalPolicy, Stack
from aws_cdk import aws_dynamodb as ddb
from aws_cdk import aws_kms as kms
from aws_cdk import aws_s3 as s3
from constructs import Construct


class DataStack(Stack):
    def __init__(self, scope: Construct, cid: str, **kw):
        super().__init__(scope, cid, **kw)
        self.key = kms.Key(self, "DataKey", enable_key_rotation=True, removal_policy=RemovalPolicy.DESTROY)

        self.bucket = s3.Bucket(self, "DataBucket", encryption=s3.BucketEncryption.KMS, encryption_key=self.key,
                                block_public_access=s3.BlockPublicAccess.BLOCK_ALL, enforce_ssl=True,
                                event_bridge_enabled=True,
                                removal_policy=RemovalPolicy.DESTROY, auto_delete_objects=True)

        self.table = ddb.Table(self, "Table",
                               partition_key=ddb.Attribute(name="PK", type=ddb.AttributeType.STRING),
                               sort_key=ddb.Attribute(name="SK", type=ddb.AttributeType.STRING),
                               billing_mode=ddb.BillingMode.PAY_PER_REQUEST,
                               encryption=ddb.TableEncryption.CUSTOMER_MANAGED, encryption_key=self.key,
                               removal_policy=RemovalPolicy.DESTROY)
        self.table.add_global_secondary_index(
            index_name="GSI1",
            partition_key=ddb.Attribute(name="GSI1PK", type=ddb.AttributeType.STRING),
            sort_key=ddb.Attribute(name="created_at", type=ddb.AttributeType.STRING))
