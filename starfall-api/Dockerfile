FROM public.ecr.aws/lambda/python:3.11
ARG CODEARTIFACT_INDEX_URL
COPY pyproject.toml ./
COPY app ./app
RUN pip install --no-cache-dir --extra-index-url "$CODEARTIFACT_INDEX_URL" .
CMD ["app.main.handler"]
