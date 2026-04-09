import sqlite3

DB_path = "movies.db"
con = None
cur = None

def DBI_init():
    global con, cur
    con = sqlite3.connect(DB_path)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

def get_column(column):
    cur.execute(f"SELECT {column} FROM movies")
    return [row[column] for row in cur]

def get_columns(columns):
    cur.execute(f"SELECT {columns} FROM movies")
    return cur.fetchall()

def get_full():
    cur.execute("SELECT * FROM movies")
    return {row["id"]: row for row in cur}

def DBI_close():
    con.close()
