import mysql.connector
from mysql.connector import Error

def create_connection(host, user, password, database=None):
    try:
        conn = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database,
            auth_plugin="mysql_native_password",
            use_pure=True,
            connection_timeout=5
        )
        if conn.is_connected():
            print("Connected to MySQL")
            return conn
    except Error as e:
        print("Connection error:", e)
    return None

def create_database(conn):
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS SchoolDB")
    print("Database ready")

def create_tables(conn):
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Students ( 
            id INT AUTO_INCREMENT PRIMARY KEY,     -- Unique student ID
            name VARCHAR(100),                     -- Student name
            age INT,                               -- Student age
            grade VARCHAR(10)                      -- Student grade
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Classes(
            class_id INT AUTO_INCREMENT PRIMARY KEY,
            student_id INT,
            subject VARCHAR(50),
            score INT,
            FOREIGN KEY(student_id) REFERENCES Students(id)
        )
    """)
    print("Tables ready")

def reset_tables(conn):
    cursor = conn.cursor()
    cursor.execute("SET FOREIGN_KEY_CHECKS=0")
    cursor.execute("TRUNCATE TABLE Classes")
    cursor.execute("TRUNCATE TABLE Students")
    cursor.execute("SET FOREIGN_KEY_CHECKS=1")
    conn.commit()
    print("Tables cleaned & auto-increment reset")

def insert_data(conn):
    cursor = conn.cursor()
    students = [
        ("Alice", 14, "8th"),
        ("Bob", 15, "9th"),
        ("Charlie", 13, "7th"),
        ("David", 14, "8th")
    ]
    cursor.executemany(
        "INSERT INTO Students(name, age, grade) VALUES(%s, %s, %s)",
        students
    )

    cursor.execute("SELECT id, name FROM Students")
    student_ids = {name: sid for sid, name in cursor.fetchall()}

    classes = [
        (student_ids["Alice"], "Math", 85),
        (student_ids["Alice"], "Science", 90),
        (student_ids["Bob"], "Math", 78),
        (student_ids["Bob"], "Science", 82),
        (student_ids["Charlie"], "Math", 92),
        (student_ids["David"], "Math", 88),
    ]
    cursor.executemany(
        "INSERT INTO Classes(student_id, subject, score) VALUES(%s, %s, %s)",
        classes
    )
    conn.commit()
    print("Sample data inserted safely")

def display_data(conn):
    cursor = conn.cursor()
    print("\n--- Students ---")
    cursor.execute("SELECT * FROM Students")
    for row in cursor.fetchall():
        print(row)

    print("\n--- Student Scores (JOIN) ---")
    cursor.execute("""
        SELECT s.name, c.subject, c.score
        FROM Students s
        JOIN Classes c ON s.id = c.student_id
    """)
    for row in cursor.fetchall():
        print(row)

def update_and_delete(conn):
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE Students SET grade=%s WHERE name=%s",
        ("9th", "Alice")
    )
    cursor.execute(
        """
        DELETE FROM Classes
        WHERE student_id IN (
            SELECT id FROM Students WHERE name=%s
        )
        """, ("Charlie",)
    )
    conn.commit()
    print("Update and delete done")

# Example usage:
if __name__ == "__main__":
    conn = create_connection("localhost", "root", "Renuka@01")
    if conn:
        create_database(conn)
        conn.database = "SchoolDB"
        create_tables(conn)
        reset_tables(conn)
        insert_data(conn)
        display_data(conn)
        update_and_delete(conn)
        display_data(conn)
        conn.close()