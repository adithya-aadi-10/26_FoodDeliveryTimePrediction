import os
from pathlib import Path
import psycopg

def main():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            cur.execute(Path("database/schema.sql").read_text())
            cur.execute("CREATE TEMP TABLE staging (LIKE orders INCLUDING DEFAULTS)")
            for name in ["train","validation","test","festival"]:
                with cur.copy("COPY staging FROM STDIN WITH (FORMAT CSV, HEADER TRUE)") as copy:
                    with open(f"data/generated/{name}.csv","rb") as f:
                        while chunk:=f.read(1024*1024):
                            copy.write(chunk)
            cur.execute("INSERT INTO orders SELECT * FROM staging ON CONFLICT (order_id) DO NOTHING")
            cur.execute("SELECT count(*) FROM orders")
            print("Stored orders:",cur.fetchone()[0])

if __name__=="__main__":
    main()
