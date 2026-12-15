"""Rebuild and benchmark a private PostgreSQL schema, leaving public tables intact."""

import os
from pathlib import Path
import subprocess
import sys
import uuid

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo

from database import load


def main():
    subprocess.run([sys.executable, "data/generate.py"], check=True)
    subprocess.run(["docker", "compose", "up", "-d", "db"], check=True)
    subprocess.run(
        [
            "docker",
            "compose",
            "exec",
            "-T",
            "db",
            "sh",
            "-c",
            "until pg_isready -U delivery -d delivery; do sleep 1; done",
        ],
        check=True,
        timeout=90,
    )
    url = os.getenv(
        "DATABASE_URL", "postgresql://delivery:local_demo_only@localhost:5432/delivery"
    )
    schema = "benchmark_" + uuid.uuid4().hex
    identifier = sql.Identifier(schema)
    output = Path("reports")
    output.mkdir(exist_ok=True)
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(sql.SQL("CREATE SCHEMA {}").format(identifier))
        try:
            conn.execute(sql.SQL("SET search_path TO {}").format(identifier))
            os.environ["DATABASE_URL"] = make_conninfo(
                url, options=f"-c search_path={schema}"
            )
            load.main()
            conn.execute("ANALYZE orders")
            for phase in ("before", "after"):
                if phase == "after":
                    conn.execute(Path("database/indexes.sql").read_text())
                cursor = conn.execute(Path("database/benchmark.sql").read_text())
                with (output / f"{phase}_indexes.txt").open(
                    "w", encoding="utf-8"
                ) as report:
                    while True:
                        for row in cursor:
                            print(row[0], file=report)
                        if not cursor.nextset():
                            break
        finally:
            conn.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(identifier))


if __name__ == "__main__":
    main()
