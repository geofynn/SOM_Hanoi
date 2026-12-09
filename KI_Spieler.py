# @author Julian Kortz
# source for pygame: https://www.pygame.org/docs/


from tracemalloc import start
from Spielfeld import Spielfeld
from SOMPiBrain import SOMPiBrain
from Spieler import Spieler
import time
import numpy as np
import matplotlib.pyplot as plt


#Reward-Funktion
Reward_Ziel = 100
Reward_Zug = -1
Reward_illegal = -10
AKTIONEN = [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)] #mögliche Aktionen

class KI_Spieler(Spielfeld):
    def __init__(self, anzahl_Spielsteine):
        super().__init__(anzahl_Spielsteine)
        self.brain = SOMPiBrain(3 ** anzahl_Spielsteine, len(AKTIONEN), gamma=0.95)
        self.zuege_pro_episode = []   # für den Plot: Züge jeder Trainingsepisode

    def get_state(self):
        state = 0
        for zeile in range(self.anzahl_Spielsteine):
            for stab in range(3):
                wert = self.Feld[zeile, stab]
                if wert != 0:
                    state += stab * 3 ** (wert - 1)
        return state

    def step(self, action):
        start, ziel = AKTIONEN[action]
        if not self.zug_ausfuehren(start, ziel):     # Spielfeld prüft ob der Zug legal ist
            return self.get_state(), Reward_illegal, False

        done = self.ist_geloest()   # prüft ob das Spiel gelöst ist
        reward = Reward_Ziel if done else Reward_Zug # Belohnung für die Lösung ansonsten Bestrafung
        return self.get_state(), reward, done

    def reset(self):
        self.Feld[:, :] = 0
        self.create_spielfeld()
        return self.get_state()

    def trainieren(self, episoden=5000):
        print("Training gestartet.")
        self.zuege_pro_episode = []                              
        for i in range(episoden):
            state = self.reset()
            done = False
            while not done:
                action = self.brain.get_action(state)
                next_state, reward, done = self.step(action)
                state = self.brain.reward_action(state, next_state, action, reward)
            self.zuege_pro_episode.append(self.zuege)            # Züge dieser Episode merken
        print("Training beendet.")

    def lernkurve_zeigen(self):
        zuege = self.zuege_pro_episode
        optimal = 2 ** self.anzahl_Spielsteine - 1
        episoden = range(1, len(zuege) + 1)

        plt.figure(figsize=(9, 5))
        plt.plot(episoden, zuege, linewidth=0.8, alpha=0.6, label="Züge pro Episode")

        fenster = max(1, len(zuege) // 20)          #Durchschnitt über 20 Episoden
        mittel = np.convolve(zuege, np.ones(fenster) / fenster, mode="valid")
        plt.plot(range(fenster, len(zuege) + 1), mittel, linewidth=2.5, label=f"Durchschnitt ({fenster} Episoden)")

        plt.axhline(optimal, linestyle="--", color="green", label=f"Optimum ({optimal} Züge)")
        plt.yscale("log")                            
        plt.xlabel("Trainingsepisode")
        plt.ylabel("benötigte Züge (log)")
        plt.title(f"Lernkurve der KI - {self.anzahl_Spielsteine} Scheiben")
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.savefig(f"lernkurve_{self.anzahl_Spielsteine}.png", dpi=150)
        plt.show()

    def vorfuehren(self, pause=0.7): #Pause damit man in der GUI die Züge sehen kann
        state = self.reset()
        done = False
        while not done:
            if not self.zeige("KI spielt ..."):
                return
            time.sleep(pause)
            action = self.brain.get_action(state, explore=False)
            state, reward, done = self.step(action)
            if reward == Reward_illegal:
                print("Illegaler Zug - mehr trainieren!")
                return
        info = f"Gelöst in {self.zuege} Zügen (optimal: {2 ** self.anzahl_Spielsteine - 1})"
        print(info)
        while self.zeige(info):
            time.sleep(0.05)