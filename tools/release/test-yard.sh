#!/bin/sh
# Starts the tech demo in the test yard (F2 cycles day, golden hour, night).
#
# Written with help from Claude (Anthropic) via Claude Code.
# Made with ❤️ from your friendly hacker - er2oneousbit
cd "$(dirname "$0")" && exec ./Nevermore2.x86_64 -- --yard "$@"
