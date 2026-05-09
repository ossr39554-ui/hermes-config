#!/bin/bash
# 启动 Hermes Dashboard（每天第一次使用时）

kill $(lsof -t -i:9119) 2>/dev/null
cd ~/.hermes/hermes-agent && source venv/bin/activate && python -m hermes_cli.main dashboard --no-open &
sleep 3 && open http://127.0.0.1:9119
