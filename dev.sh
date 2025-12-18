#!/bin/bash

docker build -t vlm-wildfire-detector-server .
docker compose -f docker-compose-dev.yml up --force-recreate