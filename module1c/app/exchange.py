from module1c.app.database import get_connection
from module1c.app.schemas import DirectorySchema

# === Маппинг типов 1С → PostgreSQL ===
PG_TYPE_MAP = {
    "string": "TEXT",
    "number": "NUMERIC",
    "integer": "INTEGER",
    "boolean": "BOOLEAN"
}


def create_table_if_not_exists(data: DirectorySchema) -> None:
    """
    Создаёт таблицу в PostgreSQL на основе метаданных справочника 1С
    """
    table_name = data.directory
    primary_key = data.primary_key

    columns_sql = []

    for field in data.fields:
        pg_type = PG_TYPE_MAP.get(field.type, "TEXT")
        column_def = f'"{field.name}" {pg_type}'

        if field.name == primary_key:
            column_def += " PRIMARY KEY"

        columns_sql.append(column_def)

    create_table_sql = f'''
        CREATE TABLE IF NOT EXISTS "{table_name}" (
            {", ".join(columns_sql)}
        );
    '''

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(create_table_sql)
        conn.commit()


def import_directory(data: DirectorySchema) -> int:
    """
    Импорт (выгрузка из 1С) справочника в PostgreSQL
    """
    create_table_if_not_exists(data)

    table = data.directory
    pk = data.primary_key

    if not data.records:
        return 0

    with get_connection() as conn, conn.cursor() as cur:
        for row in data.records:
            columns = list(row.keys())
            values = list(row.values())

            update_clause = ", ".join(
                f'"{c}" = EXCLUDED."{c}"'
                for c in columns if c != pk
            )

            insert_sql = f'''
                INSERT INTO "{table}" ({", ".join(f'"{c}"' for c in columns)})
                VALUES ({", ".join(["%s"] * len(values))})
                ON CONFLICT ("{pk}") DO UPDATE
                SET {update_clause};
            '''

            cur.execute(insert_sql, values)

        conn.commit()

    return len(data.records)


def export_directory(table_name: str) -> dict:
    """
    Экспорт (загрузка в 1С) справочника из PostgreSQL
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(f'SELECT * FROM "{table_name}"')
        records = cur.fetchall()

    return {
        "directory": table_name,
        "records": records
    }
