import sqlite3

conn = sqlite3.connect('crime_database.db')
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS criminals")

cursor.execute('''
CREATE TABLE criminals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    crime TEXT,
    location TEXT,
    status TEXT,
    year_caught TEXT,
    punishment TEXT,
    current_prison TEXT,
    photo TEXT
)
''')

conn.commit()
conn.close()

print("DB RESET DONE")