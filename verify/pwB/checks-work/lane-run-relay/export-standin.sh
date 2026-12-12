#!/bin/bash
head -c 4097 /dev/zero | tr "\0" e >&2
echo "L7: 1 files"
echo "exit=0"
