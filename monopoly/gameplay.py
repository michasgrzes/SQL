import random
import time
from sql_connection import sql

class Game:
    def __init__(self):
        self.players = [1, 2, 3]
        self.current = 1

    def roll_dice(self):
        a = random.randint(1, 6)
        b = random.randint(1, 6)
        print(f'You rolled {a} and {b}')
        return a + b, a == b, a, b

    def next_player(self):
        idx = self.players.index(self.current)
        self.current = self.players[(idx + 1) % len(self.players)]
        return self.current

    def human_buy_prompt(self, player_id, tile):
        cost = tile[5]
        if cost is None:
            return False
        while True:
            ch = input(f"Buy {tile[2]} for ${cost}? (y/n) ").strip().lower()
            if ch == 'y':
                ok = sql.buy_property(player_id, tile[0])
                if ok:
                    print("You bought it")
                else:
                    print("Cannot afford")
                return ok
            else:
                return False

    def bot_buy(self, bot_id, tile):
        cost = tile[5] or 0
        player = sql.get_player_info(bot_id)
        if player[2] >= cost and random.random() < 0:
            sql.buy_property(bot_id, tile[0])
            print(f"{player[1]} bought {tile[2]}")
            return True
        else:
            print(f"{player[1]} did not buy {tile[2]}")
            return False

    def handle_tile(self, player_id):
        player = sql.get_player_info(player_id)
        pos = player[3]
        tile = sql.get_tile_info(pos + 1)
        ttype = tile[3]
        print(f"On {tile[2]} ({ttype})")

        if ttype == 'go':
            print("Landing on GO")

        elif ttype == 'tax':
            amount = 100 if 'Luxury' in tile[2] else 200
            print(f"Tax: pay {amount}")
            sql.pay_to_bank(player_id, amount)

        elif ttype == 'free_parking':
            print("Free Parking")

        elif ttype == 'jail':
            player_info = sql.get_player_info(player_id)
            if player_info[5] == 1:
                print("In jail")
            else:
                print("Just visiting")

        elif ttype == 'go_to_jail':
            print("Go to jail!")
            sql.set_player_in_jail(player_id, 1)
            sql.change_player_position(10, player_id)

        elif ttype == 'property':
            owner = tile[4]
            if owner is None:
                if player_id == 1:
                    self.human_buy_prompt(player_id, tile)
                else:
                    self.bot_buy(player_id, tile)
            elif owner != player_id:
                rent = sql.get_rent_amount(tile[0])
                print(f"Pay rent {rent} to player {owner}")
                sql.pay_rent(player_id, tile[0])

        elif ttype == 'station':
            owner = tile[4]
            if owner is None:
                if player_id == 1:
                    self.human_buy_prompt(player_id, tile)
                else:
                    self.bot_buy(player_id, tile)
            elif owner != player_id:
                rent = sql.get_rent_amount(tile[0])
                print(f"Station rent {rent}")
                sql.pay_rent(player_id, tile[0])

        elif ttype == 'utility':
            owner = tile[4]
            if owner is None:
                if player_id == 1:
                    self.human_buy_prompt(player_id, tile)
                else:
                    self.bot_buy(player_id, tile)
            elif owner != player_id:
                roll = random.randint(1, 6) + random.randint(1, 6)
                rent = sql.get_rent_amount(tile[0], roll)
                print(f"Utility roll {roll} => rent {rent}")
                sql.pay_rent(player_id, tile[0], roll)

        elif ttype == 'chance':
            card = sql.get_card_from_deck('chance')
            if card:
                print("Chance:", card[1])
                sql.apply_card(card, player_id)
                new_pos = sql.get_player_info(player_id)[3]
                if new_pos != pos:
                    self.handle_tile(player_id)

        elif ttype == 'community_chest':
            card = sql.get_card_from_deck('community_chest')
            if card:
                print("Community Chest:", card[1])
                sql.apply_card(card, player_id)
                new_pos = sql.get_player_info(player_id)[3]
                if new_pos != pos:
                    self.handle_tile(player_id)

    def get_list_of_buildable_properties(self, player_id):
        props = []
        for tile_id in range(1, 41):
            t = sql.get_tile_info(tile_id)
            if t[3] != 'property':
                continue
            if t[4] != player_id:
                continue
            houses = t[14] or 0
            if houses >= 5:
                continue
            color = t[6]
            if not sql.owner_owns_color(player_id, color):
                continue
            props.append(t)
        return props

    def building_phase(self, player_id):
        props = self.get_list_of_buildable_properties(player_id)

        if len(props) == 0:
            return

        while True:
            if len(props) == 0:
                print("You cannot build more houses.")
                break

            ch = input("Build a house on any owned street? (y/n) ").strip().lower()
            if ch != 'y':
                break

            for t in props:
                print(f"{t[0]}: {t[2]} houses={t[14]} cost={t[13]}")

            sel = int(input("Tile ID: "))
            ok = sql.add_house(player_id, sel)
            if ok:
                print("House built")
            else:
                print("Cannot build")

    def play_turn(self, player_id):
        p = sql.get_player_info(player_id)

        if p[5] == 1:
            if player_id == 1:
                ch = input("Pay $50 to get out? (y/n) ").strip().lower()
                if ch == 'y':
                    sql.pay_to_bank(player_id, 50)
                    sql.release_player_from_jail(player_id)
                else:
                    sql.increment_jail_turn(player_id)
                    if sql.get_player_info(player_id)[4] >= 3:
                        sql.pay_to_bank(player_id, 50)
                        sql.release_player_from_jail(player_id)
            else:
                if random.random() < 0.5:
                    sql.pay_to_bank(player_id, 50)
                    sql.release_player_from_jail(player_id)
                else:
                    sql.increment_jail_turn(player_id)
            return

        doubles = 0
        survived = True

        while True:
            steps, is_double, a, b = self.roll_dice()
            sql.move_player(steps, player_id)

            self.handle_tile(player_id)

            if sql.check_if_bankrupt(player_id):
                survived = False
                break

            if not is_double:
                break

            doubles += 1
            if doubles >= 3:
                sql.set_player_in_jail(player_id, 1)
                sql.change_player_position(10, player_id)
                survived = False
                break

        if survived and player_id == 1:
            self.building_phase(player_id)

    def remove_bankrupt_players(self):
        for pid in self.players[:]:
            if sql.check_if_bankrupt(pid):
                print(f"Removing bankrupt player with id: {pid}")
                self.players.remove(pid)

    def loop(self):
        print("Starting game. You are Player 1.")
        while True:
            self.remove_bankrupt_players()

            if len(self.players) == 1:
                winner = sql.get_player_info(self.players[0])
                print("Game over. Winner:", winner[1])
                break

            p = sql.get_player_info(self.current)
            print("---------------")
            print(f"{p[1]} money {p[2]}")

            if self.current == 1:
                a = input("Get info or press Enter to continue...").strip().lower()
                if a == 'info':
                    print('players info:')
                    for pid in self.players:
                        info = sql.get_player_info(pid)
                        print(f'player {info[0]}: {info[1]} money: {info[2]} pos: {info[3] + 1} in_jail: {info[5]}')
                    print('properties info:')
                    for tile_id in range(1, 41):
                        t = sql.get_tile_info(tile_id)
                        owner = t[4] if t[4] is not None else 'Bank'
                        print(f'tile {t[0]}: {t[2]} type: {t[3]} owner: {owner} houses: {t[14]}')

            self.play_turn(self.current)
            time.sleep(0.1)

            self.next_player()

            if sql.check_if_bankrupt(self.current):
                continue

if __name__ == "__main__":
    g = Game()
    g.loop()
    sql.close()
