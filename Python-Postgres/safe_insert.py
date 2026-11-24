import psycopg2
from psycopg2 import errors
from db import execute_returning


def add_student(matric, first, last, email=None):
    try:
        row = execute_returning(
            "INSERT INTO students (matric_no, first_name, last_name, email) "
            "VALUES (%s, %s, %s, %s) RETURNING student_id;",
            (matric, first, last, email),
        )
        return row[0]

    except errors.UniqueViolation as e:
        if e.diag.constraint_name == "students_matric_no_key":
            print(f"Matric number {matric} is already registered.")
        elif e.diag.constraint_name == "students_email_key":
            print(f"The email {email} is already in use.")
        else:
            print("Duplicate value:", e.diag.constraint_name)
        return None

    except errors.NotNullViolation:
        print("A required field is missing.")
        return None
        
    except errors.ForeignKeyViolation:
        print("That student or course doesn't exist, or other records still depend on it.")
        return None
    
    except errors.CheckViolation:
        print("A value is outside its allowed range (scores must be 0 to 100).")
        return None

    except errors.UndefinedTable:
        print("Programmer error: a table name in the SQL is misspelled.")
        return None

    except psycopg2.OperationalError as e:
        print("Can't reach the database. Is PostgreSQL running?")
        print("Details:", e)
        return None

    except psycopg2.Error as e:
        print("Unexpected database problem:", e)
        return None


new_id = add_student("CSC/2024/040", "Bola", "Ade", "bola.ade@example.com")
print("Result:", new_id)

again = add_student("CSC/2024/040", "Bola", "Ade", "other@example.com")
print("Result:", again)

same_email = add_student("CSC/2024/041", "Kemi", "Ade", "bola.ade@example.com")
print("Result:", same_email)