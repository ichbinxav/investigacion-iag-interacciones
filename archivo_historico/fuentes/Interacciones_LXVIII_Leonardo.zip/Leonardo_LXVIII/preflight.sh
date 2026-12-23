#!/usr/bin/env bash
set -u
printf '\n--- HOST ---\n'
hostname
whoami
printf '\n--- PROJECTS ---\n'
if command -v saldo >/dev/null 2>&1; then saldo; fi
if command -v sacctmgr >/dev/null 2>&1; then sacctmgr -n -P show association where user="$USER" format=Account,Partition,QOS; fi
printf '\n--- PARTITIONS ---\n'
sinfo -s
printf '\n--- JOBS ---\n'
squeue -u "$USER"
printf '\n--- STORAGE ---\n'
for folder in "${WORK:-}" "${SCRATCH:-}" "$HOME"; do [[ -z "$folder" ]] || df -h "$folder"; done
printf '\n--- MODULES ---\n'
if type module >/dev/null 2>&1; then module avail 2>&1 | grep -Ei 'pytorch|torch|conda|python|cuda|singularity|apptainer' || true; fi
