# VLE solver environment. Grading files are never part of this build context.
FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    numpy \
    pillow \
    opencv-python-headless \
    scipy

WORKDIR /workspace
COPY assets/c1.mp4 assets/c2.mp4 assets/c3.mp4 assets/c4.mp4 /workspace/clips/
COPY assets/c5.mp4 assets/c6.mp4 assets/c7.mp4 /workspace/clips/

CMD ["sleep", "infinity"]
