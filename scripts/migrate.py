"""Back up and upgrade the stopped VPS database, keeping ten pre-deploy copies."""

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from alembic import command
from alembic.config import Config

db = Path(os.environ["DB_PATH"])
backups = Path(os.environ["BACKUP_DIR"])
backups.mkdir(exist_ok=True)
stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
snapshot = backups / f"predeploy-{stamp}.db"

with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as source:
    if not source.execute("SELECT version_num FROM alembic_version").fetchall():
        raise RuntimeError("Missing Alembic revision. Check the database before migrating.")
    with sqlite3.connect(snapshot) as dest:
        source.backup(dest)
print(f"Backup written to {snapshot}", flush=True)
command.upgrade(Config("alembic.ini"), "head")
for old in sorted(backups.glob("predeploy-*.db"))[:-10]:
    old.unlink()
