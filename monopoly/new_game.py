import os
if os.path.exists("monopoly.db"):
    os.remove("monopoly.db")


from gameplay import Game
from sql_connection import sql

if __name__ == "__main__":
    g = Game()
    g.loop()
    sql.close()