FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements.txt
WORKDIR /projeto
ENTRYPOINT ["python", "-m"]
