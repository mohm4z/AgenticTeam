#!/bin/bash
head -c 4097 /dev/zero | tr "\0" b
head -c 4097 /dev/zero | tr "\0" c >&2
