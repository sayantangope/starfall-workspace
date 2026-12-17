import os

TABLE = os.environ.get("STARFALL_TABLE", "starfall")
DATA_BUCKET = os.environ.get("STARFALL_DATA_BUCKET", "starfall-data")
STATE_MACHINE_ARN = os.environ.get("STARFALL_STATE_MACHINE_ARN", "")
