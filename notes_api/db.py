import psycopg

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS notes (
    id SERIAL PRIMARY KEY,
    body TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
)
"""


def _connect(config):
    return psycopg.connect(
        host=config["DB_HOST"],
        port=config["DB_PORT"],
        dbname=config["DB_NAME"],
        user=config["DB_USER"],
        password=config["DB_PASSWORD"],
        connect_timeout=3,
    )


def _row_to_dict(row):
    return {"id": row[0], "body": row[1], "created_at": row[2].isoformat()}


def check_db(config):
    with _connect(config) as conn:
        conn.execute("SELECT 1")


def add_note(config, body):
    with _connect(config) as conn:
        conn.execute(CREATE_TABLE_SQL)
        row = conn.execute(
            "INSERT INTO notes (body) VALUES (%s) RETURNING id, body, created_at",
            (body,),
        ).fetchone()
    return _row_to_dict(row)


def list_notes(config, limit=100):
    with _connect(config) as conn:
        conn.execute(CREATE_TABLE_SQL)
        rows = conn.execute(
            "SELECT id, body, created_at FROM notes ORDER BY id DESC LIMIT %s",
            (limit,),
        ).fetchall()
    return [_row_to_dict(r) for r in rows]
