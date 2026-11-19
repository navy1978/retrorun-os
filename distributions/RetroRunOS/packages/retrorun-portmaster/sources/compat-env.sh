# SPDX-License-Identifier: MIT
# Preview compatibility for read-only firmware without /usr/bin/retroarch yet.
# Production also installs a real /usr/bin/retroarch entry point.
function retroarch() { "${RETRORUN_PM_INTEGRATION:-/usr/lib/retrorun-portmaster}/retroarch" "$@"; }
function /usr/bin/retroarch() { retroarch "$@"; }
