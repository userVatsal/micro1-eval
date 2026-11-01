#!/usr/bin/env python3
"""QuantTrap entry point.

    python run_eval.py selfcheck          # offline: prove the grader works
    python run_eval.py run                # full eval on the default models
    python run_eval.py run --models anthropic:claude-opus-5-5 --runs 3
"""
from quanttrap.cli import main

if __name__ == "__main__":
    main()
