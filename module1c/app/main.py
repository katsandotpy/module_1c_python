from fastapi import FastAPI
from module1c.app.schemas import DirectorySchema
from module1c.app.exchange import import_directory, export_directory

app = FastAPI(
    title="1C Integration Module",
    description="Универсальный модуль интеграции 1С ↔ PostgreSQL",
    version="1.0"
)

@app.post("/directory/import")
def api_import_directory(data: DirectorySchema):
    imported_count = import_directory(data)
    return {
        "status": "ok",
        "imported": imported_count
    }

# Обновлённый маршрут для экспорта: поддержка и GET, и POST
@app.get("/directory/export/{table_name}")
@app.post("/directory/export/{table_name}")
def api_export_directory(table_name: str):
    return export_directory(table_name)
