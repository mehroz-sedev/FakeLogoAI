
from sqlalchemy import inspect, text
from app.database import engine

inspector = inspect(engine)

if "users" not in inspector.get_table_names():
    raise RuntimeError("Users table not found. Run the backend first.")

columns = {
    column["name"]
    for column in inspector.get_columns("users")
}

if "is_admin" not in columns:
    with engine.begin() as connection:
        connection.execute(
            text(
                "ALTER TABLE users "
                "ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0"
            )
        )

    print("Migration successful: is_admin column added.")
else:
    print("Migration already applied.")
