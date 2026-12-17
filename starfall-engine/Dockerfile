# One image for both Lambda (container image) and Fargate.
FROM public.ecr.aws/lambda/python:3.11
COPY pyproject.toml ./
COPY starfall_engine ./starfall_engine
COPY worker ./worker
RUN pip install --no-cache-dir .
CMD ["worker.handler.handler"]
