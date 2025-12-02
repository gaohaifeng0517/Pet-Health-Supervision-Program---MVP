#!/bin/bash
export PATH="/Users/gaohaifeng/Library/Python/3.9/bin:$PATH"
cd "$(dirname "$0")"
uvicorn main:app --reload --host 0.0.0.0 --port 3000
