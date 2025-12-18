#!/bin/bash

source ./env.sh
curl http://localhost:4024/api/sagenode/inference/wildfire -H "Content-Type: application/json" -d '{"user": "'$SAGE_USER'", "password": "'$SAGE_PASS'"}' | python3 -m json.tool