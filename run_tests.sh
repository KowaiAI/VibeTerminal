#!/bin/bash
cd /home/hibiscus/Documents/Claude/vibeterminal
python -m pytest tests/unit/ -v --tb=short --cov=src/vibeterminal --cov-report=term-missing
