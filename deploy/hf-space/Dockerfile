# Hugging Face Space (Docker, free CPU) for the FinSight API.
# Pulls the code from GitHub, loads the synthetic dataset into a private
# MariaDB at build time, and serves FastAPI on port 7860.
FROM python:3.11-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends mariadb-server mariadb-client git \
 && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user PATH=/home/user/.local/bin:$PATH PYTHONUNBUFFERED=1
WORKDIR /home/user

# Change REF if the deploy changes live on another branch.
ARG REPO=https://github.com/divyammadaan/FinSight.git
ARG REF=main
RUN git clone --depth 1 --branch "$REF" "$REPO" app

WORKDIR /home/user/app/backend
RUN pip install --no-cache-dir --user -r requirements.txt
RUN bash deploy/init_db.sh

EXPOSE 7860
CMD ["bash", "deploy/start.sh"]
