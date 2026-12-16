from contextlib import contextmanager

from sqlalchemy.engine import make_url
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from langgraph.checkpoint.postgres import PostgresSaver

from src.db import DATABASE_URL


@contextmanager
def abrir_checkpointer():
    url = make_url(DATABASE_URL).set(
        drivername="postgresql"
    )

    pool = ConnectionPool(
        conninfo=url.render_as_string(hide_password=False),
        min_size=1,
        max_size=2,
        open=False,
        timeout=10,
        kwargs={
            "autocommit": True,
            "prepare_threshold": 0,
            "row_factory": dict_row,
        },
    )

    try:
        pool.open(wait=True, timeout=15)

        checkpointer = PostgresSaver(pool)
        checkpointer.setup()

        yield checkpointer

    finally:
        pool.close()
