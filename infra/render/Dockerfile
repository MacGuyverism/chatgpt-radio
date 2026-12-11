FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg tzdata \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY radio_*.py chatgpt-radio-audio.zip ./
COPY android/app/src/main/assets/station-cues/ android/app/src/main/assets/station-cues/
COPY master/ master/
COPY infra/render/run.py ./render_run.py
CMD ["python", "-u", "render_run.py"]
COPY infra/render/preview_worker.py ./preview_worker.py
ENTRYPOINT ["python", "-u", "/app/preview_worker.py"]
CMD []
