import sqlite3

def get_db():
    con = sqlite3.connect("farm2go.db")
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = get_db()
    con.executescript(open("Schema.sql").read())
    con.commit()
    con.close()
    
    