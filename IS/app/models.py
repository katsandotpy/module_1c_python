from app.database import get_connection


# ===== TABLES =====
def get_tables():
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        return [r["table_name"] for r in cur.fetchall()]


# ===== METADATA =====
def get_columns(table_name):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name = %s
            ORDER BY ordinal_position
        """, (table_name,))
        return cur.fetchall()


def get_primary_key(table_name):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute("""
            SELECT kcu.column_name
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu
              ON tc.constraint_name = kcu.constraint_name
            WHERE tc.constraint_type = 'PRIMARY KEY'
              AND tc.table_schema = 'public'
              AND tc.table_name = %s
        """, (table_name,))
        row = cur.fetchone()
        return row["column_name"] if row else None


# ===== DATA =====
def fetch_data(table_name):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(f'SELECT * FROM "{table_name}"')
        return cur.fetchall()


def insert_row(table_name, pk_column, data: dict):
    cols = ', '.join(f'"{k}"' for k in data)
    placeholders = ', '.join(['%s'] * len(data))
    values = list(data.values())

    query = f'''
        INSERT INTO "{table_name}" ({cols})
        VALUES ({placeholders})
        RETURNING "{pk_column}"
    '''

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(query, values)
        pk_value = cur.fetchone()[pk_column]
        conn.commit()
        return pk_value



def update_row(table_name, pk_column, pk_value, data: dict):
    set_clause = ', '.join(f'"{k}" = %s' for k in data)
    values = list(data.values()) + [pk_value]

    query = f'''
        UPDATE "{table_name}"
        SET {set_clause}
        WHERE "{pk_column}" = %s
    '''

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(query, values)
        conn.commit()


def delete_row(table_name, pk_column, pk_value):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            f'DELETE FROM "{table_name}" WHERE "{pk_column}" = %s',
            (pk_value,)
        )
        conn.commit()
