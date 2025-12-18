#!/bin/bash

docker build -t vlm-wildfire-detector-server .
docker compose up -d --force-recreate