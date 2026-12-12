#!/bin/bash
for i in $(seq 10 49); do printf "%s %0196d\n" "$i" 0; done
