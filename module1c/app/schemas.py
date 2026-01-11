from pydantic import BaseModel
from typing import List, Dict, Any


class FieldSchema(BaseModel):
    name: str
    type: str


class DirectorySchema(BaseModel):
    directory: str           # имя таблицы в PostgreSQL
    primary_key: str         # первичный ключ
    fields: List[FieldSchema]
    records: List[Dict[str, Any]]
