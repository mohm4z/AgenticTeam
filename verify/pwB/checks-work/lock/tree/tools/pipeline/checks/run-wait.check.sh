#!/bin/bash
echo "ran $$" >> "$STAND_LOG"
if [ -n "$STAND_SIGNAL" ]; then : > "$STAND_SIGNAL"; while [ ! -e "$STAND_RELEASE" ]; do sleep 1; done; fi
echo "PASS stand-in"
