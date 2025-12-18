FROM nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04

WORKDIR /app

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get -y update
RUN apt-get -y install python3 python3-pip
# 11.4
# RUN python3 -m pip install --upgrade pip
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

RUN apt-get -y install python3 sqlite3 uvicorn

COPY . .

# ENTRYPOINT [ "/usr/bin/bash" ]
# ENTRYPOINT ["python3", "main.py"]
ENTRYPOINT ["./start.sh"]
