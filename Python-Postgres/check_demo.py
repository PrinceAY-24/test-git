from db import fetch_one

print(fetch_one("SELECT COUNT(*) FROM departments WHERE name = 'Save Demo';"))