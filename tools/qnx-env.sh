#!/usr/bin/env bash
# Source the user's official SDK environment in this task only; never copy it into Git.
set -e
if [ "$#" -lt 2 ] || [ ! -f "$1" ]; then
    echo "Choose the existing official SDK environment script. No SDK was installed or downloaded." >&2
    exit 2
fi
everyware_sdk_script=$1
shift
everyware_tool_dir=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
source "$everyware_sdk_script"
exec python3 "$everyware_tool_dir/workbench.py" "$@"
