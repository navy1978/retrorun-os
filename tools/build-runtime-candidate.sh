#!/bin/sh
# Overlay candidates must retain the exact prepared OS src/ tree. Supply the
# normal SDK compiler/sysroot flags through the environment or make arguments.
set -eu
if [ "$#" -lt 2 ];then
 printf '%s\n' 'Usage: build-runtime-candidate.sh CANDIDATE_SOURCE PREPARED_OS_SOURCE [make arguments...]' >&2
 exit 2
fi
task_source=$1
task_reference=$2
shift 2
task_tools=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
python3 "$task_tools/check-retrorun-runtime-source.py" --source "$task_source" --reference "$task_reference"
make -C "$task_source" "$@"
python3 "$task_tools/check-retrorun-runtime-source.py" --source "$task_source" --reference "$task_reference"
