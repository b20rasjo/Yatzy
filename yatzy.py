import random
from collections import Counter
from typing import List, Optional

# Huvudklass för Yatzy-spelet
class Yatzy:
    def __init__(self):
        # Initialiserar spelets variabler
        self.players: List[Player] = []
        self.num_dice = 0
        self.dice: Optional[Dice] = None
        self.scoreboard: Optional[ScoreBoard] = None
        self.rounds = 0
        self.MAX_ROUNDS = 0
        # Kör setup-metoden automatiskt när en Yatzy-instans skapas
        self.setup_game()

    def setup_game(self):
        """Konfigurerar spelet genom att fråga efter antal tärningar och spelare."""
        print("--- Välkommen till Yatzy! ---")
        
        # Frågar användaren om antal tärningar (5 eller 6)
        self.num_dice = self._get_valid_input(
            "Vill du spela med 5 eller 6 tärningar? ",
            [5, 6],
            "Ogiltigt antal tärningar. Välj antingen 5 eller 6."
        )
        
        # Skapar instanser av Dice- och ScoreBoard-klasserna baserat på valet
        self.dice = Dice(self.num_dice)
        self.scoreboard = ScoreBoard(self.num_dice)
        # Sätter max antal rundor beroende på om det är 5 eller 6 tärningar
        self.MAX_ROUNDS = 15 if self.num_dice == 5 else 20
        
        # Frågar användaren om antal spelare (1-6)
        num_players = self._get_valid_input(
            "Hur många ska spela? (1-6) ",
            range(1, 7),
            "Ogiltigt antal spelare. Endast 1-6 spelare tillåtna."
        )
        
        # Skapar Player-instanser för varje spelare och lägger till dem i listan
        for i in range(num_players):
            player_name = input(f"Ange namn för spelare {i+1}: ").upper()
            self.players.append(Player(player_name, self.num_dice))

        print("\n--- Spelare skapade ---")
        for p in self.players:
            print(f"Spelare: {p.player_name}")

    def _get_valid_input(self, prompt: str, valid_values, error_msg: str) -> int:
        """Hjälpmetod för att säkerställa att användaren anger ett giltigt heltal."""
        while True:
            try:
                value = int(input(prompt))
                if value in valid_values:
                    return value
                else:
                    print(error_msg)
            except ValueError:
                print("Ogiltig inmatning. Ange ett heltal.")

    def start_game(self):
        """Startar spelet och kör en runda per spelare tills max antal rundor har uppnåtts."""
        while self.rounds < self.MAX_ROUNDS:
            self.play_round()
            self.rounds += 1
        self.end_game()

    def end_game(self):
        """Avslutar spelet, visar slutpoängen och tillkännager vinnaren."""
        print("\n--- Spelet är slut ---")
        self.scoreboard.display_all_final_scores(self.players)
        
        # Hitta vinnaren genom att jämföra totalpoängen för alla spelare
        winner = max(self.players, key=lambda p: self.scoreboard.calculate_total(p))
        print(f"\n{winner.player_name} vann med {self.scoreboard.calculate_total(winner)} poäng!")
        
    def play_round(self):
        """Hanterar en hel runda där varje spelare får en tur."""
        print(f"\n--- Börjar runda {self.rounds + 1} av {self.MAX_ROUNDS} ---")
        for player in self.players:
            print(f"\n{player.player_name} tur:")
            self.take_turn(player)

    def take_turn(self, player):
        """Hanterar en spelares tur med upp till tre kast."""
        self.scoreboard.display_player_scorecard(player)
        rolls_left = 3
        
        # Första kastet av alla tärningar
        self.dice.roll_all()
        
        while rolls_left > 1:
            print(f"{player.player_name} har {rolls_left-1} kast kvar.")
            
            # Frågar vilka tärningar spelaren vill spara
            keep_choice = input(
                f"Vilka tärningar vill du spara? (ange siffror 1-{self.num_dice} med mellanslag, t.ex. '1 3 5')\n"
                "Tryck 'ENTER' för att spara alla tärningar.\n"
                "Skriv 'KASTA' för att kasta om alla: "
            ).strip().upper()
            
            if keep_choice == "":
                # Spelaren vill spara alla tärningar
                print("Du behåller dina tärningar som de är.")
                break # Avslutar loop för kast
            elif keep_choice == "KASTA":
                # Spelaren vill kasta om alla tärningar
                self.dice.roll_all()
            else:
                # Spelaren har valt specifika tärningar att spara
                dice_indices = self._parse_dice_indices(keep_choice)
                if dice_indices is not None:
                    self.dice.reroll_except(dice_indices)
                else:
                    print(f"Ogiltig inmatning. Välj tärningar med siffrorna 1-{self.num_dice}.")
                    continue # Fortsätter loopen för att be om ny inmatning
            
            rolls_left -= 1
            
        self.scoreboard.display_player_scorecard(player)
        print(f"\n{player.player_name} slutresultat i denna runda:")
        self.dice.display()
        
        self._handle_scoring(player)

    def _parse_dice_indices(self, input_str: str) -> Optional[List[int]]:
        """Parsar användarens inmatning av tärningsnummer till Python-index (0-baserade)."""
        try:
            dice_indices = []
            for s in input_str.split():
                dice_index = int(s) - 1
                if 0 <= dice_index < self.num_dice:
                    dice_indices.append(dice_index)
                else:
                    return None
            return dice_indices
        except ValueError:
            return None

    def _handle_scoring(self, player):
        """Hanterar poängsättning för spelaren efter en tur."""
        while True:
            # Skapar en lista över kombinationer som spelaren kan välja att spara poäng på
            available_to_score = [
                key for key, value in player.scorecard.items() 
                if value is None and key not in ["BONUS", "SUMMA", "TOTALT"] 
                and self.scoreboard.calculate_score(key, self.dice.dices) > 0
            ]
            
            print("\nTillgängliga kombinationer:", ", ".join(available_to_score))
            print("Du kan också skriva 'STRYK' för att nolla en ruta.")

            choice = input("Välj en kombination att spara poäng på: ").strip().upper()

            if choice == "STRYK":
                # Spelaren vill stryka en kombination
                if self._strike_combination(player):
                    break
            elif choice in available_to_score:
                # Spelaren har valt en giltig kombination att spara
                score = self.scoreboard.calculate_score(choice, self.dice.dices)
                player.scorecard[choice] = score
                print(f"{player.player_name} fick {score} poäng för {choice}.")
                self.scoreboard.update_sums_and_totals(player)
                break
            else:
                print("Ogiltigt val. Välj från listan eller stryk en kombination.")

    def _strike_combination(self, player) -> bool:
        """Hanterar logiken för att stryka en kombination (lägga till 0 poäng)."""
        # Skapar en lista över kombinationer som kan strykas
        available_to_strike = [
            key for key, value in player.scorecard.items() 
            if value is None and key not in ["BONUS", "SUMMA", "TOTALT"]
        ]
        
        if not available_to_strike:
            print("Det finns inga kombinationer kvar att stryka.")
            return False

        print("\nTillgängliga kombinationer att stryka:", ", ".join(available_to_strike))
        
        while True:
            strike_choice = input("Välj en kombination att stryka: ").strip().upper()
            if strike_choice in available_to_strike:
                player.scorecard[strike_choice] = 0
                print(f"{strike_choice} ströks, 0 poäng lades till.")
                self.scoreboard.update_sums_and_totals(player)
                return True
            else:
                print("Ogiltigt val eller kombinationen är redan tagen. Försök igen.")

# Klass som representerar en spelare och deras poängtavla
class Player:
    # Konstanter för olika poängkategorier baserat på regeluppsättning
    BASE_CATEGORIES = {
        "ETTOR": None, "TVÅOR": None, "TREOR": None, "FYROR": None, "FEMMOR": None, "SEXOR": None, 
        "SUMMA": None, "BONUS": None, 
        "ETT PAR": None, "TVÅ PAR": None, "TRETAL": None, "FYRTAL": None, 
        "LITEN STEGE": None, "STOR STEGE": None, "KÅK": None, "CHANS": None, "YATZY": None, 
        "TOTALT": None
    }
    # Extra kategorier för 6 tärningar
    SIX_DICE_CATEGORIES = {
        "TRE PAR": None, "FEMTAL": None, "FULL STEGE": None, 
        "HUS": None, "TORN": None
    }

    def __init__(self, player_name: str, num_dice: int):
        self.player_name = player_name
        # Skapar en kopia av de grundläggande kategorierna
        self.scorecard = self.BASE_CATEGORIES.copy()
        
        # Lägger till de extra kategorierna om man spelar med 6 tärningar
        if num_dice == 6:
            self.scorecard.update(self.SIX_DICE_CATEGORIES)

# Klass för att hantera tärningarna
class Dice:
    # ASCII-art för att representera tärningssidorna
    DICE_EMOJI = {
        1: ["┌───────┐", "│       │", "│   ●   │", "│       │", "└───────┘"],
        2: ["┌───────┐", "│ ●     │", "│       │", "│     ● │", "└───────┘"],
        3: ["┌───────┐", "│ ●     │", "│   ●   │", "│     ● │", "└───────┘"],
        4: ["┌───────┐", "│ ●   ● │", "│       │", "│ ●   ● │", "└───────┘"],
        5: ["┌───────┐", "│ ●   ● │", "│   ●   │", "│ ●   ● │", "└───────┘"],
        6: ["┌───────┐", "│ ●   ● │", "│ ●   ● │", "│ ●   ● │", "└───────┘"],
    }

    def __init__(self, num_dice: int):
        self.num_dice = num_dice
        # Skapar en lista för att hålla tärningsvärdena
        self.dices = [0] * self.num_dice

    def roll_all(self):
        """Kastar alla tärningar till slumpmässiga värden mellan 1 och 6."""
        self.dices = [random.randint(1, 6) for _ in range(self.num_dice)]
        self.display()

    def reroll_except(self, keep_indices: List[int]):
        """Kastar om tärningar som inte har valts att sparas."""
        for i in range(self.num_dice):
            if i not in keep_indices:
                self.dices[i] = random.randint(1, 6)
        self.display()

    def display(self):
        """Skriver ut tärningarna som ASCII-konst för en mer visuell upplevelse."""
        dice_art = [self.DICE_EMOJI[d] for d in self.dices]
        
        for i in range(5):
            line = "   ".join([dice_art[j][i] for j in range(self.num_dice)])
            print(line)
        
        # Skriver ut numreringen under tärningarna för enklare val
        print("   ".join([f"    {i+1}    " for i in range(self.num_dice)]))

# Klass för att hantera poängberäkning och poängtavla
class ScoreBoard:
    def __init__(self, num_dice: int):
        self.num_dice = num_dice

    def calculate_score(self, combination: str, dice_values: List[int]) -> int:
        """Beräknar poängen för en specifik kombination baserat på tärningarnas värden."""
        counts = Counter(dice_values)
        total = sum(dice_values)
        
        # Övre sektionen (Ettor till Sexor)
        if combination in ["ETTOR", "TVÅOR", "TREOR", "FYROR", "FEMMOR", "SEXOR"]:
            dice_value = {"ETTOR": 1, "TVÅOR": 2, "TREOR": 3, "FYROR": 4, "FEMMOR": 5, "SEXOR": 6}[combination]
            return counts[dice_value] * dice_value
        
        # Par, Tretal och Fyrtal
        pairs = [die for die, count in counts.items() if count >= 2]
        if combination == "ETT PAR":
            return max(pairs) * 2 if pairs else 0
        
        if combination == "TVÅ PAR":
            if len(pairs) >= 2:
                top_pairs = sorted(pairs, reverse=True)[:2]
                return sum(pair * 2 for pair in top_pairs)
            return 0
        
        if combination == "TRE PAR" and self.num_dice == 6:
            if len(pairs) >= 3:
                top_pairs = sorted(pairs, reverse=True)[:3]
                return sum(pair * 2 for pair in top_pairs)
            return 0
        
        # Tal (Tretal, Fyrtal, Femtal)
        for die, count in counts.items():
            if combination == "TRETAL" and count >= 3:
                return die * 3
            if combination == "FYRTAL" and count >= 4:
                return die * 4
            if combination == "FEMTAL" and count >= 5 and self.num_dice == 6:
                return die * 5
        
        # Stegar
        unique_dice = sorted(set(dice_values))
        if combination == "LITEN STEGE" and unique_dice == [1, 2, 3, 4, 5]:
            return 15
        if combination == "STOR STEGE" and unique_dice == [2, 3, 4, 5, 6]:
            return 20
        if combination == "FULL STEGE" and self.num_dice == 6 and unique_dice == [1, 2, 3, 4, 5, 6]:
            return 21
        
        # Kombinationer baserade på antal
        count_values = sorted(counts.values())
        if combination == "KÅK" and count_values == [2, 3]:
            return total
        if combination == "HUS" and self.num_dice == 6 and count_values == [3, 3]:
            return total
        if combination == "TORN" and self.num_dice == 6 and count_values == [2, 4]:
            return total
        
        # Speciella kombinationer
        if combination == "CHANS":
            return total
        if combination == "YATZY" and len(counts) == 1:
            return 50 if self.num_dice == 5 else 100
        
        return 0
    
    def update_sums_and_totals(self, player):
        """Beräknar och uppdaterar summa, bonus och totalpoäng på spelarens poängtavla."""
        # Beräknar summan av den övre sektionen
        upper_categories = ["ETTOR", "TVÅOR", "TREOR", "FYROR", "FEMMOR", "SEXOR"]
        upper_score = sum(player.scorecard[cat] for cat in upper_categories if player.scorecard[cat] is not None)
        player.scorecard["SUMMA"] = upper_score
        
        # Beräknar bonus
        bonus_threshold = 63 if self.num_dice == 5 else 84
        bonus_amount = 50 if self.num_dice == 5 else 100
        player.scorecard["BONUS"] = bonus_amount if upper_score >= bonus_threshold else 0
        
        # Beräknar den totala poängen
        excluded_keys = {"SUMMA", "BONUS", "TOTALT"}
        total_score = sum(score for key, score in player.scorecard.items() 
                         if key not in excluded_keys and score is not None)
        total_score += player.scorecard["BONUS"]
        player.scorecard["TOTALT"] = total_score
        
    def calculate_total(self, player) -> int:
        """Returnerar den totala poängen för en spelare från deras poängtavla."""
        return player.scorecard["TOTALT"] or 0

    def display_player_scorecard(self, player):
        """Skriver ut poängtavlan för en enskild spelare i ett läsbart format."""
        print(f"\n--- {player.player_name} poängtavla ---")
        for combination, score in player.scorecard.items():
            display_score = score if score is not None else ""
            print(f"{combination:<15}: {display_score}")

    def display_all_final_scores(self, players):
        """Skriver ut slutresultatet för alla spelare."""
        print("\n--- Slutresultat ---")
        for player in players:
            print(f"{player.player_name}: {self.calculate_total(player)} poäng")


if __name__ == "__main__":
    game = Yatzy()
    game.start_game()