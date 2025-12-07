import sqlite3
import os
import random

DB_FILE = "monopoly.db"

class SQLConnection:
    def __init__(self, db_path=DB_FILE):
        need_init = not os.path.exists(db_path)
        self.conn = sqlite3.connect(db_path)
        self.c = self.conn.cursor()
        if need_init:
            self.init_db()
        self.create_default_players()

    def init_db(self):
        self.c.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY,
            name TEXT,
            money INTEGER,
            position INTEGER,
            jail_turns INTEGER,
            in_jail INTEGER
        )
        """)
        self.c.execute("""
        CREATE TABLE IF NOT EXISTS board_tiles (
            id INTEGER PRIMARY KEY,
            position INTEGER,
            name TEXT,
            type TEXT,
            owner_id INTEGER,
            cost INTEGER,
            color TEXT,
            rent_0 INTEGER,
            rent_1 INTEGER,
            rent_2 INTEGER,
            rent_3 INTEGER,
            rent_4 INTEGER,
            rent_5 INTEGER,
            house_cost INTEGER,
            houses INTEGER
        )
        """)
        self.c.execute("""
        CREATE TABLE IF NOT EXISTS cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            deck TEXT,
            text TEXT,
            action TEXT
        )
        """)
        self.conn.commit()
        self._populate_default_board()
        self._populate_cards()
        self.conn.commit()

    def _populate_default_board(self):
        self.c.execute("SELECT COUNT(*) FROM board_tiles")
        if self.c.fetchone()[0] > 0:
            return
        tiles = [
            (1, 0, 'Go', 'go', None, None, None, None, None, None, None, None, None, None, 0),
            (2, 1, 'konopacka', 'property', None, 60, 'Brown', 2,10,30,90,160,250,50,0),
            (3, 2, 'Community Chest', 'community_chest', None, None, None, None, None, None, None, None, None, None,0),
            (4, 3, 'stalowa', 'property', None, 60, 'Brown',4,20,60,180,320,450,50,0),
            (5, 4, 'Income Tax', 'tax', None, None, None, None, None, None, None, None, None, None,0),
            (6, 5, 'zachodni', 'station', None, 200, 'Station',25,50,100,200,None,None,None,0),
            (7, 6, 'radzyminska', 'property', None, 100, 'Light Blue',6,30,90,270,400,550,50,0),
            (8, 7, 'Chance', 'chance', None, None, None, None, None, None, None, None, None, None,0),
            (9, 8, 'jagiellonska', 'property', None, 100, 'Light Blue',6,30,90,270,400,550,50,0),
            (10, 9, 'targowa', 'property', None, 120, 'Light Blue',8,40,100,300,450,600,50,0),
            (11, 10, 'Jail / Just Visiting', 'jail', None, None, None, None, None, None, None, None, None, None,0),
            (12, 11, 'plowiecka', 'property', None, 140, 'Pink',10,50,150,450,625,750,100,0),
            (13, 12, 'elektrownia', 'utility', None, 150, 'Utility',4,None,None,None,None,None,None,0),
            (14, 13, 'marsa', 'property', None, 140, 'Pink',10,50,150,450,625,750,100,0),
            (15, 14, 'grochowska', 'property', None, 160, 'Pink',12,60,180,500,700,900,100,0),
            (16, 15, 'gdanski', 'station', None, 200, 'Station',25,50,100,200,None,None,None,0),
            (17, 16, 'obozowa', 'property', None, 180, 'Orange',14,70,200,550,750,950,100,0),
            (18, 17, 'Community Chest', 'community_chest', None, None, None, None, None, None, None, None, None, None,0),
            (19, 18, 'gorczewska', 'property', None, 180, 'Orange',14,70,200,550,750,950,100,0),
            (20, 19, 'wolska', 'property', None, 200, 'Orange',16,80,220,600,800,1000,100,0),
            (21, 20, 'Free Parking', 'free_parking', None, None, None, None, None, None, None, None, None, None,0),
            (22, 21, 'mickiewicza', 'property', None, 220, 'Red',18,90,250,700,875,1050,150,0),
            (23, 22, 'Chance', 'chance', None, None, None, None, None, None, None, None, None, None,0),
            (24, 23, 'słowackiego', 'property', None, 220, 'Red',18,90,250,700,875,1050,150,0),
            (25, 24, 'wilsona', 'property', None, 240, 'Red',20,100,300,750,925,1100,150,0),
            (26, 25, 'wschodnia', 'station', None, 200, 'Station',25,50,100,200,None,None,None,0),
            (27, 26, 'Swietokrzyska', 'property', None, 260, 'Yellow',22,110,330,800,975,1150,150,0),
            (28, 27, 'krakowskie przedmiescie', 'property', None, 260, 'Yellow',22,110,330,800,975,1150,150,0),
            (29, 28, 'wodociagi', 'utility', None, 150, 'Utility',4,None,None,None,None,None,None,0),
            (30, 29, 'nowy swiat', 'property', None, 280, 'Yellow',24,120,360,850,1025,1200,150,0),
            (31, 30, 'Go To Jail', 'go_to_jail', None, None, None, None, None, None, None, None, None, None,0),
            (32, 31, 'plac trzech krzyzy', 'property', None, 300, 'Green',26,130,390,900,1100,1275,200,0),
            (33, 32, 'marszalkowska', 'property', None, 300, 'Green',26,130,390,900,1100,1275,200,0),
            (34, 33, 'Community Chest', 'community_chest', None, None, None, None, None, None, None, None, None, None,0),
            (35, 34, 'al. jerozolimskie', 'property', None, 320, 'Green',28,150,450,1000,1200,1400,200,0),
            (36, 35, 'centralny', 'station', None, 200, 'Station',25,50,100,200,None,None,None,0),
            (37, 36, 'Chance', 'chance', None, None, None, None, None, None, None, None, None, None,0),
            (38, 37, 'belwederska', 'property', None, 350, 'Dark Blue',35,175,500,1100,1300,1500,200,0),
            (39, 38, 'Luxury Tax', 'tax', None, None, None, None, None, None, None, None, None, None,0),
            (40, 39, 'aleje ujazdowskie', 'property', None, 400, 'Dark Blue',50,200,600,1400,1700,2000,200,0),
        ]
        self.c.executemany("""
        INSERT INTO board_tiles (id,position,name,type,owner_id,cost,color,rent_0,rent_1,rent_2,rent_3,rent_4,rent_5,house_cost,houses)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, tiles)
        self.conn.commit()

    def _populate_cards(self):
        self.c.execute("SELECT COUNT(*) FROM cards")
        if self.c.fetchone()[0] > 0:
            return
        chance = [
            ("chance","Advance to Go (Collect $200)","go|200"),
            ("chance","Bank pays you dividend of $50","receive_bank|50"),
            ("chance","Get Out of Jail Free Card","get_out_of_jail|0"),
            ("chance","Go Back 3 Spaces","move_relative|-3"),
            ("chance","Go to Jail. Go directly to Jail, do not pass Go, do not collect $200","go_to_jail|0"),
            ("chance","Pay poor tax of $15","pay_bank|-15"),
            ("chance","Your building loan matures. Collect $150","receive_bank|150"),
            ("chance","Advance to RED 3. If you pass Go, collect $200","advance_to_color|Red"),
            ("chance","Advance to zachodni. If you pass Go, collect $200","advance_to_name|zachodni"),
            ("chance","Advance to the nearest Utility","advance_to_nearest|utility"),
            ("chance","Advance to the nearest Railroad","advance_to_nearest|station"),
            ("chance","Take a trip to PINK 1","advance_to_color|Pink"),
            ("chance","You have been elected Chairman of the Board. Pay each player $50","pay_each_player|50"),
            ("chance","Make general repairs on all your property. For each house pay $25, for each hotel pay $100","repair_houses|0"),
            ("chance","Go to DARK BLUE 2","advance_to_color|Dark Blue"),
        ]
        community = [
            ("community_chest","Advance to Go (Collect $200)","go|200"),
            ("community_chest","Bank error in your favor. Collect $200","receive_bank|200"),
            ("community_chest","Doctor's fees. Pay $50","pay_bank|-50"),
            ("community_chest","Get Out of Jail Free Card","get_out_of_jail|0"),
            ("community_chest","Go to Jail. Go directly to jail, do not pass Go, do not collect $200","go_to_jail|0"),
            ("community_chest","Grand Opera Night. Collect $10 from every player for opening night seats","receive_from_each|10"),
            ("community_chest","Holiday Fund matures. Receive $100","receive_bank|100"),
            ("community_chest","Income tax refund. Collect $50","receive_bank|50"),
            ("community_chest","It is your birthday. Collect $10 from the bank","receive_bank|10"),
            ("community_chest","Life insurance matures. Collect $100","receive_bank|100"),
            ("community_chest","Pay hospital fees of $100","pay_bank|-100"),
            ("community_chest","Pay school fees of $50","pay_bank|-50"),
            ("community_chest","Receive $25 consultancy fee","receive_bank|25"),
            ("community_chest","You are assessed for street repairs: pay $40 per house","repair_houses|0"),
            ("community_chest","You have won second prize in a beauty contest. Collect $10","receive_bank|10"),
            ("community_chest","Tax refund. Receive $20","receive_bank|20"),
        ]
        deck = chance + community
        self.c.executemany("INSERT INTO cards (deck,text,action) VALUES (?,?,?)", deck)
        self.conn.commit()

    def create_default_players(self):
        self.c.execute("SELECT COUNT(*) FROM players")
        if self.c.fetchone()[0] > 0:
            return
        players = [
            (1,'Player',1500,0,0,0),
            (2,'Bot 1',1500,0,0,0),
            (3,'Bot 2',1500,0,0,0),
        ]
        self.c.executemany("INSERT INTO players (id,name,money,position,jail_turns,in_jail) VALUES (?,?,?,?,?,?)", players)
        self.conn.commit()

    def get_player_info(self, player_id):
        self.c.execute("SELECT id,name,money,position,jail_turns,in_jail FROM players WHERE id = ?", (player_id,))
        return self.c.fetchone()

    def get_all_players(self):
        self.c.execute("SELECT id,name,money,position,jail_turns,in_jail FROM players ORDER BY id")
        return self.c.fetchall()

    def move_player(self, steps, player_id):
        self.c.execute("SELECT position FROM players WHERE id = ?", (player_id,))
        cur = self.c.fetchone()[0]
        new = (cur + steps) % 40
        self.c.execute("UPDATE players SET position = ? WHERE id = ?", (new, player_id))
        if cur + steps >= 40:
            self.receive_from_bank(player_id, 200)
        self.conn.commit()

    def change_player_position(self, new_position, player_id):
        self.c.execute("UPDATE players SET position = ? WHERE id = ?", (new_position, player_id))
        self.conn.commit()

    def get_tile_info(self, tile_id):
        self.c.execute("SELECT id,position,name,type,owner_id,cost,color,rent_0,rent_1,rent_2,rent_3,rent_4,rent_5,house_cost,houses FROM board_tiles WHERE id = ?", (tile_id,))
        return self.c.fetchone()

    def tile_type(self, tile_id):
        self.c.execute("SELECT type FROM board_tiles WHERE id = ?", (tile_id,))
        r = self.c.fetchone()
        return r[0] if r else None

    def buy_property(self, player_id, property_id):
        tile = self.get_tile_info(property_id)
        if not tile:
            return False
        cost = tile[5]
        if cost is None:
            return False
        self.c.execute("SELECT money FROM players WHERE id = ?", (player_id,))
        money = self.c.fetchone()[0]
        if money < cost:
            return False
        self.c.execute("UPDATE players SET money = money - ? WHERE id = ?", (cost, player_id))
        self.c.execute("UPDATE board_tiles SET owner_id = ? WHERE id = ?", (player_id, property_id))
        self.conn.commit()
        return True

    def add_house(self, player_id, property_id):
        tile = self.get_tile_info(property_id)
        if not tile:
            return False
        owner = tile[4]
        if owner != player_id:
            return False
        houses = tile[14] or 0
        if houses >= 5:
            return False
        cost = tile[13] or 0
        self.c.execute("SELECT money FROM players WHERE id = ?", (player_id,))
        money = self.c.fetchone()[0]
        if money < cost:
            return False
        self.c.execute("UPDATE players SET money = money - ? WHERE id = ?", (cost, player_id))
        self.c.execute("UPDATE board_tiles SET houses = ? WHERE id = ?", (houses + 1, property_id))
        self.conn.commit()
        return True

    def owner_owns_color(self, owner_id, color):
        if color is None:
            return False
        self.c.execute("SELECT COUNT(*) FROM board_tiles WHERE color = ?", (color,))
        total = self.c.fetchone()[0]
        if total == 0:
            return False
        self.c.execute("SELECT COUNT(*) FROM board_tiles WHERE color = ? AND owner_id = ?", (color, owner_id))
        owned = self.c.fetchone()[0]
        return owned == total

    def get_rent_amount(self, property_id, dice_roll=None):
        tile = self.get_tile_info(property_id)
        if not tile:
            return 0
        ttype = tile[3]
        owner = tile[4]
        if ttype == 'property':
            houses = tile[14] or 0
            if houses > 0:
                col = f"rent_{houses}"
                self.c.execute(f"SELECT {col} FROM board_tiles WHERE id = ?", (property_id,))
                val = self.c.fetchone()[0]
                return val or 0
            else:
                base = tile[7] or 0
                color = tile[6]
                if owner and self.owner_owns_color(owner, color):
                    return base * 2
                return base
        if ttype == 'station':
            if not owner:
                return 0
            self.c.execute("SELECT COUNT(*) FROM board_tiles WHERE type = 'station' AND owner_id = ?", (owner,))
            cnt = self.c.fetchone()[0]
            rents = [25,50,100,200]
            idx = max(0,min(3,cnt-1))
            return rents[idx]
        if ttype == 'utility':
            if not owner:
                return 0
            self.c.execute("SELECT COUNT(*) FROM board_tiles WHERE type = 'utility' AND owner_id = ?", (owner,))
            cnt = self.c.fetchone()[0]
            if dice_roll is None:
                return 0
            return (4 if cnt==1 else 10) * dice_roll
        return 0

    def pay_rent(self, payer_id, property_id, dice_roll=None):
        rent = self.get_rent_amount(property_id, dice_roll)
        if rent <= 0:
            return False
        self.c.execute("SELECT owner_id FROM board_tiles WHERE id = ?", (property_id,))
        owner = self.c.fetchone()[0]
        if owner is None:
            return False
        self.c.execute("UPDATE players SET money = money - ? WHERE id = ?", (rent, payer_id))
        self.c.execute("UPDATE players SET money = money + ? WHERE id = ?", (rent, owner))
        self.conn.commit()
        return True

    def pay_to_bank(self, payer_id, amount):
        self.c.execute("UPDATE players SET money = money - ? WHERE id = ?", (amount, payer_id))
        self.conn.commit()

    def receive_from_bank(self, receiver_id, amount):
        self.c.execute("UPDATE players SET money = money + ? WHERE id = ?", (amount, receiver_id))
        self.conn.commit()

    def check_if_bankrupt(self, player_id):
        self.c.execute("SELECT money FROM players WHERE id = ?", (player_id,))
        m = self.c.fetchone()[0]
        return m < 0

    def set_player_in_jail(self, player_id, value):
        if value:
            self.c.execute("UPDATE players SET in_jail = 1, jail_turns = 0 WHERE id = ?", (player_id,))
        else:
            self.c.execute("UPDATE players SET in_jail = 0, jail_turns = 0 WHERE id = ?", (player_id,))
        self.conn.commit()

    def release_player_from_jail(self, player_id):
        self.c.execute("UPDATE players SET in_jail = 0, jail_turns = 0 WHERE id = ?", (player_id,))
        self.conn.commit()

    def increment_jail_turn(self, player_id):
        self.c.execute("UPDATE players SET jail_turns = jail_turns + 1 WHERE id = ?", (player_id,))
        self.conn.commit()

    def get_card_from_deck(self, deck_name):
        self.c.execute("SELECT id,text,action FROM cards WHERE deck = ?", (deck_name,))
        rows = self.c.fetchall()
        if not rows:
            return None
        return random.choice(rows)

    def apply_card(self, card_row, player_id):
        if not card_row:
            return None
        text = card_row[1]
        action = card_row[2]
        parts = action.split("|")
        cmd = parts[0]
        arg = parts[1] if len(parts) > 1 else None
        if cmd == 'go':
            self.change_player_position(0, player_id)
            if arg:
                self.receive_from_bank(player_id, int(arg))
            return text
        if cmd == 'receive_bank':
            self.receive_from_bank(player_id, int(arg or 0))
            return text
        if cmd == 'pay_bank':
            amt = -int(arg or 0)
            self.pay_to_bank(player_id, amt)
            return text
        if cmd == 'go_to_jail':
            self.set_player_in_jail(player_id, 1)
            self.change_player_position(10, player_id)
            return text
        if cmd == 'move_relative':
            rel = int(arg or 0)
            self.c.execute("SELECT position FROM players WHERE id = ?", (player_id,))
            pos = self.c.fetchone()[0]
            newpos = (pos + rel) % 40
            self.change_player_position(newpos, player_id)
            return text
        if cmd == 'advance_to_color':
            color = arg
            self.c.execute("SELECT position FROM board_tiles WHERE color = ? ORDER BY position", (color,))
            r = self.c.fetchone()
            if r:
                self.change_player_position(r[0], player_id)
            return text
        if cmd == 'advance_to_name':
            name = arg
            self.c.execute("SELECT position FROM board_tiles WHERE name LIKE ? ORDER BY position", (f"%{name}%",))
            r = self.c.fetchone()
            if r:
                self.change_player_position(r[0], player_id)
            return text
        if cmd == 'advance_to_nearest':
            kind = arg
            self.c.execute("SELECT position,id FROM board_tiles WHERE type = ? ORDER BY position", (kind,))
            rows = self.c.fetchall()
            if not rows:
                return text
            self.c.execute("SELECT position FROM players WHERE id = ?", (player_id,))
            pos = self.c.fetchone()[0]
            next_pos = None
            for p,i in rows:
                if p > pos:
                    next_pos = p
                    break
            if next_pos is None:
                next_pos = rows[0][0]
            self.change_player_position(next_pos, player_id)
            return text
        if cmd == 'get_out_of_jail':
            self.release_player_from_jail(player_id)
            return text
        if cmd == 'receive_from_each':
            amt = int(arg or 0)
            self.c.execute("SELECT id FROM players")
            for (pid,) in self.c.fetchall():
                if pid != player_id:
                    self.pay_to_bank(pid, amt)
                    self.receive_from_bank(player_id, amt)
            return text
        if cmd == 'pay_each_player':
            amt = int(arg or 0)
            self.c.execute("SELECT id FROM players")
            for (pid,) in self.c.fetchall():
                if pid != player_id:
                    self.pay_to_bank(player_id, amt)
                    self.receive_from_bank(pid, amt)
            return text
        if cmd == 'repair_houses':
            self.c.execute("SELECT SUM(houses) FROM board_tiles WHERE owner_id = ?", (player_id,))
            total_houses = self.c.fetchone()[0] or 0
            cost = total_houses * 40
            if cost > 0:
                self.pay_to_bank(player_id, cost)
            return text
        return text

    def close(self):
        self.conn.commit()
        self.conn.close()

sql = SQLConnection()
