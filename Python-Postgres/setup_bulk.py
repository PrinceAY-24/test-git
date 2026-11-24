from db import execute_change

execute_change("DROP TABLE IF EXISTS bulk_test;")
execute_change(
    "CREATE TABLE bulk_test ("
    "id SERIAL PRIMARY KEY, "
    "code VARCHAR(20) NOT NULL UNIQUE, "
    "label TEXT NOT NULL, "
    "amount NUMERIC(10,2)"
    ");"
)
print("bulk_test is ready.")