import sqlite3

DB_path = "movies.db"
con = None
cur = None

def DBI_init():
    global con, cur
    con = sqlite3.connect(DB_path)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

def DBI_get_col(col):
    cur.execute(f"SELECT {col} FROM movies")
    return [row[col] for row in cur]

def DBI_get_cols(cols):
    cur.execute(f"SELECT {cols} FROM movies")
    return cur.fetchall()

def DBI_get_full():
    cur.execute("SELECT * FROM movies")
    return cur.fetchall()

def DBI_close():
    con.close()
