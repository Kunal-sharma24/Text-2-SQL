from sqlalchemy import create_engine, inspect, text
from app.core.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)


def get_schema_context() -> str:
    """Return a concise text description of tables, columns, and foreign keys."""
    inspector = inspect(engine)
    lines = []

    for table in inspector.get_table_names(schema="public"):
        cols = [f"{col['name']} ({col['type']})" for col in inspector.get_columns(table, schema="public")]
        lines.append(f"Table: {table}")
        lines.append(f"  Columns: {', '.join(cols)}")

        fks = inspector.get_foreign_keys(table, schema="public")
        for fk in fks:
            lines.append(
                f"  FK: {fk['constrained_columns']} -> {fk['referred_table']}.{fk['referred_columns']}"
            )
    return "\n".join(lines)


def execute_query(sql: str) -> tuple[list[str], list[dict]]:
    """Run a validated SELECT query and return (columns, rows)."""
    with engine.connect() as conn:
        result = conn.execute(text(sql))
        columns = list(result.keys())
        rows = [dict(row._mapping) for row in result.fetchall()]
    return columns, rows