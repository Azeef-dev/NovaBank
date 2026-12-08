#!/bin/sh
mkdir -p bin
cobc -x -free -o bin/bankcore cobol/bankcore.cob && echo "Build successful"