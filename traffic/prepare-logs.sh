#!/bin/sh
set -eu
# Keep the raw log and any old user-maintained GeoIP datasets untouched.
umask 027
touch /logs/all.log
marker=/logs/.lab-goaccess-derived-log-v1
value='lab-goaccess-derived-log-v1;source=all.log'
if [ -L /logs/all.safe.log ] || [ -L "$marker" ]; then
  echo 'Refusing symlink for managed report log or ownership marker' >&2
  exit 1
fi
if [ -e /logs/all.safe.log ] && { [ ! -f "$marker" ] || [ "$(cat "$marker")" != "$value" ]; }; then
  echo 'Existing derived report log has no matching ownership marker; refusing replacement' >&2
  exit 1
fi
umask 077
echo "$value" > "$marker"
umask 027
# Rebuild only the managed derived cache through native Fluent Bit backfill.
: > /logs/all.safe.log
# Truncating an existing file preserves its old mode. Keep it readable by
# the report process without granting access to the raw log's group.
chgrp 65534 /logs/all.safe.log
chmod 0640 /logs/all.safe.log
