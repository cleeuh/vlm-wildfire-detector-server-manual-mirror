#!/bin/bash

# source ./env.sh

touch ./data/vlm.db
db_file="./data/vlm.db"
sqlite3 $db_file <<EOF
CREATE TABLE IF NOT EXISTS vlm (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    model TEXT,
    prompt TEXT,
    response TEXT,
    image TEXT,
    output TEXT
);
EOF

cd remote_inference && python3 inference.py &
uvicorn api:app --host 0.0.0.0 --port 4024
sleep 100