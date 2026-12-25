#!/bin/bash
# tez ko'rik: bash prev.sh <chiqish papkasi> <kadrlar "0,10,20"> [olcham 0.25]
HASH="#s${3:-0.25}" node render.mjs "$1" "$2" 1 0.85
