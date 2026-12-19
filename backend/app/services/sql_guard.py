# defence in depth security measure to prevent SQL injection attacks
import sqlglot
from sqlglot import exp


def validate_read_only_sql(sql: str) -> str:
    """Ensure the SQL is a single, read-only SELECT statement."""
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        raise ValueError("Generated SQL is empty.")

    try:
        statements = sqlglot.parse(cleaned, read="postgres")
    except Exception as exc:
        raise ValueError(f"SQL syntax parse error: {exc}") from exc

    if len(statements) != 1:
        raise ValueError("Only a single SQL statement is allowed.")

    stmt = statements[0]
    if not isinstance(stmt, (exp.Select, exp.Union)):
        raise ValueError(f"Blocked non-SELECT query type: {type(stmt).__name__}")

    # Double-check no write/DDL expressions are nested inside CTEs or subqueries
    forbidden = (exp.Drop, exp.Delete, exp.Update, exp.Insert, exp.Alter, exp.Create, exp.TruncateTable)
    if list(stmt.find_all(*forbidden)):
        raise ValueError("Blocked forbidden DDL/DML operation inside query.")

    return cleaned