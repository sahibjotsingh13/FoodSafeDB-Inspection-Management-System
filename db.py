"""Thin raw-SQL data access layer; never construct SQL from user input."""
import os
from contextlib import contextmanager

class Database:
    def __init__(self, importer=False):
        from dotenv import load_dotenv
        load_dotenv()
        self.config = dict(host=os.getenv('DB_HOST','localhost'), port=int(os.getenv('DB_PORT','3306')), database=os.getenv('DB_NAME','foodsafedb'), user=os.getenv('DB_USER','foodsafedb_app'), password=os.getenv('DB_PASSWORD',''), connection_timeout=10)
        if importer and os.getenv('IMPORT_DB_USER'):
            self.config.update(user=os.environ['IMPORT_DB_USER'], password=os.getenv('IMPORT_DB_PASSWORD',''))

    @contextmanager
    def transaction(self):
        import mysql.connector
        conn = mysql.connector.connect(**self.config)
        cur = conn.cursor(dictionary=True)
        try:
            yield cur
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()

    def query(self, sql, params=()):
        with self.transaction() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def execute(self, sql, params=()):
        with self.transaction() as cur:
            cur.execute(sql, params)
            return cur.rowcount
