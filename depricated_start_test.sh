#!/bin/bash

source ./test_env.sh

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

cd remote_inference && python3 inference.py

# tmux new-session -d -s vlm_tmux_inference
# # tmux split-window -h -t vlm_tmux_inference

# tmux send-keys -t vlm_tmux_inference:0.0 'cd remote_inference && python3 inference.py' Enter
# # tmux send-keys -t vlm_tmux_inference:0.1 'uvicorn api:app --reload --host 0.0.0.0 --port 4024' Enter

# tmux set-buffer "tmux kill-session -t vlm_tmux_inference"
# tmux bind-key q run-shell "tmux display-message 'Killing session'; tmux save-buffer - | bash"

# tmux attach-session -t vlm_tmux_inference
