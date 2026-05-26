#!/bin/bash
set -euo pipefail

BACKUP_DIR="./backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="${BACKUP_DIR}/harvest_${TIMESTAMP}.sql.gz"

echo "=== SOL Harvest Database Backup ==="

mkdir -p "$BACKUP_DIR"

echo "Creating backup: ${BACKUP_FILE}"
docker compose exec -T db pg_dump -U harvest harvest | gzip > "$BACKUP_FILE"

echo "Backup completed: ${BACKUP_FILE}"
echo "Size: $(du -h "$BACKUP_FILE" | cut -f1)"

# Keep only last 7 backups
echo "Cleaning old backups (keeping last 7)..."
ls -t "${BACKUP_DIR}"/harvest_*.sql.gz | tail -n +8 | xargs -r rm
echo "Done."
