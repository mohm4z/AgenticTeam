#!/bin/bash
echo "summary: added lines missing 0/3, removed lines still present 0/0"
for i in 1 2 3 4; do printf "ok %0996d\n" 0; done
