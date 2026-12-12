#!/bin/bash
for i in $(seq 1 50); do echo "line $i"; done
echo "MAIN BEHIND 2"
head -c 4097 /dev/zero | tr "\0" e >&2
