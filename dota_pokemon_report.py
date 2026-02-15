import csv
import math
import os
from collections import Counter

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.offsetbox import OffsetImage, AnnotationBbox

matplotlib.use("Agg")

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(PROJECT_DIR, "pokemon_img")
BADGE_DIR = os.path.join(PROJECT_DIR, "badges")

PLAYER_IDS = [
    "113635720", "297162326", "85654513", "73906393", "51737601",
    "64930541", "170584384", "87230997", "342866311", "74330933",
]

REAL_NAMES = {
    "113635720": "12at",
    "297162326": "Jmoney$",
    "85654513": "TonyDaTaco",
    "73906393": "Haunted",
    "51737601": "happy",
    "64930541": "Shiela Beouf",
    "170584384": "iDoBigDabs",
    "87230997": "Herro_Kitty",
    "342866311": "eL_niNo",
    "74330933": "Chocobo",
}

# Pokemon theme colors (from CLAUDE.md palette)
POKEMON_RED = "#FF0000"
POKEMON_BLUE = "#3B4CCA"
POKEMON_YELLOW = "#FFDE00"
POKEMON_GOLD = "#B3A125"

BG_COLOR = "#FFFBE6"
TITLE_COLOR = POKEMON_RED
ACCENT_COLOR = POKEMON_BLUE
GOLD_COLOR = POKEMON_YELLOW
DARK_COLOR = "#2A2A2A"

PLAYER_COLORS = [
    "#FF6B6B", "#51CF66", "#339AF0", "#FF922B", "#CC5DE8",
    "#20C997", "#F06595", "#FAB005", "#845EF7", "#FF8787",
]

# ---------------------------------------------------------------------------
# Gen 1 Pokemon database: trait profiles + tier (1=weakest .. 5=legendary)
# Traits: attack, defense, speed, special, support, versatility (0-10 each)
# ---------------------------------------------------------------------------
POKEMON_DB = {
    # --- Tier 5: Legendaries / Pseudo-legendaries ---
    "Mewtwo":     {"atk": 10, "def": 5, "spd": 10, "spc": 10, "sup": 2, "ver": 7, "tier": 5},
    "Mew":        {"atk": 7,  "def": 7, "spd": 7,  "spc": 10, "sup": 8, "ver": 10, "tier": 5},
    "Dragonite":  {"atk": 10, "def": 8, "spd": 8,  "spc": 7,  "sup": 3, "ver": 7, "tier": 5},
    "Articuno":   {"atk": 5,  "def": 9, "spd": 6,  "spc": 9,  "sup": 6, "ver": 5, "tier": 5},
    "Zapdos":     {"atk": 8,  "def": 6, "spd": 9,  "spc": 9,  "sup": 4, "ver": 6, "tier": 5},
    "Moltres":    {"atk": 9,  "def": 5, "spd": 8,  "spc": 9,  "sup": 3, "ver": 5, "tier": 5},

    # --- Tier 4: Fully evolved powerhouses ---
    "Charizard":  {"atk": 9,  "def": 5, "spd": 9,  "spc": 8,  "sup": 2, "ver": 6, "tier": 4},
    "Blastoise":  {"atk": 6,  "def": 9, "spd": 5,  "spc": 6,  "sup": 7, "ver": 5, "tier": 4},
    "Venusaur":   {"atk": 6,  "def": 7, "spd": 5,  "spc": 7,  "sup": 8, "ver": 6, "tier": 4},
    "Alakazam":   {"atk": 8,  "def": 3, "spd": 10, "spc": 10, "sup": 3, "ver": 6, "tier": 4},
    "Gengar":     {"atk": 8,  "def": 3, "spd": 9,  "spc": 9,  "sup": 4, "ver": 7, "tier": 4},
    "Gyarados":   {"atk": 10, "def": 6, "spd": 7,  "spc": 5,  "sup": 2, "ver": 5, "tier": 4},
    "Arcanine":   {"atk": 9,  "def": 6, "spd": 8,  "spc": 7,  "sup": 4, "ver": 6, "tier": 4},
    "Machamp":    {"atk": 10, "def": 6, "spd": 6,  "spc": 4,  "sup": 3, "ver": 4, "tier": 4},
    "Golem":      {"atk": 8,  "def": 10,"spd": 3,  "spc": 3,  "sup": 4, "ver": 3, "tier": 4},
    "Snorlax":    {"atk": 7,  "def": 10,"spd": 2,  "spc": 5,  "sup": 6, "ver": 4, "tier": 4},
    "Lapras":     {"atk": 6,  "def": 8, "spd": 4,  "spc": 8,  "sup": 9, "ver": 6, "tier": 4},
    "Exeggutor":  {"atk": 7,  "def": 6, "spd": 4,  "spc": 9,  "sup": 6, "ver": 5, "tier": 4},
    "Starmie":    {"atk": 7,  "def": 5, "spd": 9,  "spc": 8,  "sup": 7, "ver": 8, "tier": 4},
    "Nidoking":   {"atk": 8,  "def": 6, "spd": 7,  "spc": 6,  "sup": 3, "ver": 7, "tier": 4},
    "Nidoqueen":  {"atk": 7,  "def": 7, "spd": 5,  "spc": 5,  "sup": 6, "ver": 7, "tier": 4},
    "Scyther":    {"atk": 9,  "def": 4, "spd": 10, "spc": 4,  "sup": 2, "ver": 4, "tier": 4},
    "Pinsir":     {"atk": 10, "def": 7, "spd": 6,  "spc": 3,  "sup": 2, "ver": 3, "tier": 4},
    "Tauros":     {"atk": 8,  "def": 6, "spd": 9,  "spc": 4,  "sup": 2, "ver": 5, "tier": 4},
    "Aerodactyl": {"atk": 8,  "def": 4, "spd": 10, "spc": 5,  "sup": 2, "ver": 4, "tier": 4},
    "Rhydon":     {"atk": 9,  "def": 9, "spd": 3,  "spc": 3,  "sup": 3, "ver": 3, "tier": 4},
    "Kangaskhan": {"atk": 7,  "def": 7, "spd": 6,  "spc": 4,  "sup": 8, "ver": 5, "tier": 4},
    "Cloyster":   {"atk": 5,  "def": 10,"spd": 4,  "spc": 6,  "sup": 5, "ver": 3, "tier": 4},
    "Poliwrath":  {"atk": 7,  "def": 7, "spd": 5,  "spc": 5,  "sup": 6, "ver": 6, "tier": 4},
    "Ninetales":  {"atk": 6,  "def": 5, "spd": 8,  "spc": 8,  "sup": 5, "ver": 6, "tier": 4},
    "Rapidash":   {"atk": 7,  "def": 4, "spd": 10, "spc": 5,  "sup": 2, "ver": 4, "tier": 4},
    "Jolteon":    {"atk": 8,  "def": 3, "spd": 10, "spc": 8,  "sup": 3, "ver": 5, "tier": 4},
    "Flareon":    {"atk": 10, "def": 5, "spd": 5,  "spc": 7,  "sup": 3, "ver": 4, "tier": 4},
    "Vaporeon":   {"atk": 5,  "def": 8, "spd": 5,  "spc": 8,  "sup": 7, "ver": 5, "tier": 4},
    "Dragonair":  {"atk": 6,  "def": 5, "spd": 7,  "spc": 7,  "sup": 5, "ver": 7, "tier": 4},
    "Kabutops":   {"atk": 9,  "def": 7, "spd": 7,  "spc": 4,  "sup": 2, "ver": 4, "tier": 4},
    "Omastar":    {"atk": 5,  "def": 9, "spd": 3,  "spc": 8,  "sup": 4, "ver": 4, "tier": 4},

    # --- Tier 3: Strong mid-evolutions & solid Pokemon ---
    "Pikachu":    {"atk": 5,  "def": 3, "spd": 8,  "spc": 6,  "sup": 5, "ver": 7, "tier": 3},
    "Raichu":     {"atk": 7,  "def": 4, "spd": 9,  "spc": 7,  "sup": 4, "ver": 6, "tier": 3},
    "Charmeleon": {"atk": 7,  "def": 4, "spd": 7,  "spc": 6,  "sup": 2, "ver": 5, "tier": 3},
    "Wartortle":  {"atk": 5,  "def": 7, "spd": 5,  "spc": 5,  "sup": 5, "ver": 5, "tier": 3},
    "Ivysaur":    {"atk": 5,  "def": 5, "spd": 5,  "spc": 5,  "sup": 6, "ver": 5, "tier": 3},
    "Kadabra":    {"atk": 7,  "def": 2, "spd": 9,  "spc": 9,  "sup": 3, "ver": 5, "tier": 3},
    "Haunter":    {"atk": 7,  "def": 3, "spd": 8,  "spc": 8,  "sup": 4, "ver": 6, "tier": 3},
    "Machoke":    {"atk": 8,  "def": 5, "spd": 5,  "spc": 3,  "sup": 3, "ver": 4, "tier": 3},
    "Primeape":   {"atk": 8,  "def": 4, "spd": 8,  "spc": 3,  "sup": 2, "ver": 4, "tier": 3},
    "Sandslash":  {"atk": 7,  "def": 8, "spd": 5,  "spc": 3,  "sup": 3, "ver": 4, "tier": 3},
    "Dugtrio":    {"atk": 7,  "def": 3, "spd": 10, "spc": 4,  "sup": 2, "ver": 4, "tier": 3},
    "Persian":    {"atk": 6,  "def": 4, "spd": 9,  "spc": 5,  "sup": 3, "ver": 5, "tier": 3},
    "Golduck":    {"atk": 6,  "def": 5, "spd": 7,  "spc": 7,  "sup": 5, "ver": 7, "tier": 3},
    "Arbok":      {"atk": 7,  "def": 5, "spd": 6,  "spc": 5,  "sup": 3, "ver": 4, "tier": 3},
    "Vileplume":  {"atk": 6,  "def": 6, "spd": 3,  "spc": 8,  "sup": 7, "ver": 5, "tier": 3},
    "Victreebel": {"atk": 8,  "def": 5, "spd": 5,  "spc": 7,  "sup": 4, "ver": 4, "tier": 3},
    "Tentacruel": {"atk": 5,  "def": 7, "spd": 7,  "spc": 8,  "sup": 5, "ver": 5, "tier": 3},
    "Magneton":   {"atk": 6,  "def": 7, "spd": 5,  "spc": 8,  "sup": 4, "ver": 4, "tier": 3},
    "Dewgong":    {"atk": 5,  "def": 7, "spd": 5,  "spc": 6,  "sup": 6, "ver": 5, "tier": 3},
    "Muk":        {"atk": 7,  "def": 7, "spd": 3,  "spc": 5,  "sup": 4, "ver": 4, "tier": 3},
    "Hypno":      {"atk": 5,  "def": 6, "spd": 5,  "spc": 8,  "sup": 7, "ver": 5, "tier": 3},
    "Kingler":    {"atk": 9,  "def": 7, "spd": 5,  "spc": 3,  "sup": 2, "ver": 3, "tier": 3},
    "Electrode":  {"atk": 5,  "def": 4, "spd": 10, "spc": 5,  "sup": 4, "ver": 4, "tier": 3},
    "Weezing":    {"atk": 6,  "def": 8, "spd": 4,  "spc": 6,  "sup": 5, "ver": 4, "tier": 3},
    "Marowak":    {"atk": 7,  "def": 8, "spd": 4,  "spc": 3,  "sup": 3, "ver": 3, "tier": 3},
    "Hitmonlee":  {"atk": 9,  "def": 4, "spd": 7,  "spc": 3,  "sup": 2, "ver": 3, "tier": 3},
    "Hitmonchan": {"atk": 8,  "def": 6, "spd": 6,  "spc": 3,  "sup": 2, "ver": 4, "tier": 3},
    "Electabuzz": {"atk": 7,  "def": 4, "spd": 8,  "spc": 7,  "sup": 3, "ver": 5, "tier": 3},
    "Magmar":     {"atk": 8,  "def": 4, "spd": 7,  "spc": 7,  "sup": 3, "ver": 4, "tier": 3},
    "Jynx":       {"atk": 5,  "def": 3, "spd": 8,  "spc": 9,  "sup": 6, "ver": 5, "tier": 3},
    "Mr_Mime":    {"atk": 3,  "def": 8, "spd": 6,  "spc": 8,  "sup": 8, "ver": 5, "tier": 3},
    "Chansey":    {"atk": 1,  "def": 8, "spd": 3,  "spc": 7,  "sup": 10,"ver": 5, "tier": 3},
    "Wigglytuff": {"atk": 5,  "def": 4, "spd": 3,  "spc": 5,  "sup": 8, "ver": 6, "tier": 3},
    "Clefable":   {"atk": 5,  "def": 5, "spd": 4,  "spc": 7,  "sup": 7, "ver": 8, "tier": 3},
    "Porygon":    {"atk": 5,  "def": 5, "spd": 5,  "spc": 8,  "sup": 4, "ver": 8, "tier": 3},
    "Ditto":      {"atk": 5,  "def": 5, "spd": 5,  "spc": 5,  "sup": 5, "ver": 10, "tier": 3},
    "Eevee":      {"atk": 4,  "def": 4, "spd": 5,  "spc": 5,  "sup": 5, "ver": 10, "tier": 3},
    "Lickitung":  {"atk": 4,  "def": 6, "spd": 3,  "spc": 4,  "sup": 6, "ver": 5, "tier": 3},
    "Tangela":    {"atk": 4,  "def": 8, "spd": 4,  "spc": 6,  "sup": 5, "ver": 4, "tier": 3},
    "Seadra":     {"atk": 7,  "def": 6, "spd": 6,  "spc": 6,  "sup": 3, "ver": 4, "tier": 3},
    "Pidgeot":    {"atk": 6,  "def": 5, "spd": 8,  "spc": 5,  "sup": 4, "ver": 6, "tier": 3},
    "Fearow":     {"atk": 7,  "def": 4, "spd": 8,  "spc": 3,  "sup": 2, "ver": 4, "tier": 3},
    "Raticate":   {"atk": 6,  "def": 4, "spd": 8,  "spc": 3,  "sup": 2, "ver": 5, "tier": 3},
    "Butterfree": {"atk": 3,  "def": 3, "spd": 5,  "spc": 7,  "sup": 7, "ver": 6, "tier": 3},
    "Beedrill":   {"atk": 7,  "def": 3, "spd": 6,  "spc": 3,  "sup": 2, "ver": 4, "tier": 3},
    "Parasect":   {"atk": 6,  "def": 6, "spd": 2,  "spc": 5,  "sup": 6, "ver": 4, "tier": 3},
    "Venomoth":   {"atk": 5,  "def": 4, "spd": 6,  "spc": 7,  "sup": 5, "ver": 5, "tier": 3},
    "Farfetchd":  {"atk": 5,  "def": 4, "spd": 5,  "spc": 4,  "sup": 3, "ver": 5, "tier": 3},
    "Dodrio":     {"atk": 8,  "def": 4, "spd": 8,  "spc": 3,  "sup": 2, "ver": 4, "tier": 3},
    "Slowbro":    {"atk": 5,  "def": 8, "spd": 2,  "spc": 7,  "sup": 7, "ver": 5, "tier": 3},
    "Seaking":    {"atk": 6,  "def": 5, "spd": 5,  "spc": 4,  "sup": 3, "ver": 4, "tier": 3},
    "Staryu":     {"atk": 4,  "def": 4, "spd": 7,  "spc": 5,  "sup": 5, "ver": 6, "tier": 3},
    "Graveler":   {"atk": 7,  "def": 8, "spd": 3,  "spc": 3,  "sup": 3, "ver": 3, "tier": 3},

    # --- Tier 2: Early evolutions & average Pokemon ---
    "Charmander": {"atk": 5,  "def": 3, "spd": 6,  "spc": 5,  "sup": 2, "ver": 4, "tier": 2},
    "Squirtle":   {"atk": 3,  "def": 5, "spd": 4,  "spc": 4,  "sup": 5, "ver": 4, "tier": 2},
    "Bulbasaur":  {"atk": 3,  "def": 4, "spd": 3,  "spc": 5,  "sup": 5, "ver": 4, "tier": 2},
    "Jigglypuff": {"atk": 3,  "def": 2, "spd": 2,  "spc": 4,  "sup": 7, "ver": 5, "tier": 2},
    "Clefairy":   {"atk": 3,  "def": 3, "spd": 3,  "spc": 5,  "sup": 6, "ver": 7, "tier": 2},
    "Vulpix":     {"atk": 4,  "def": 3, "spd": 5,  "spc": 5,  "sup": 3, "ver": 4, "tier": 2},
    "Growlithe":  {"atk": 6,  "def": 4, "spd": 5,  "spc": 5,  "sup": 4, "ver": 4, "tier": 2},
    "Machop":     {"atk": 6,  "def": 3, "spd": 3,  "spc": 2,  "sup": 3, "ver": 3, "tier": 2},
    "Abra":       {"atk": 4,  "def": 1, "spd": 7,  "spc": 8,  "sup": 2, "ver": 4, "tier": 2},
    "Gastly":     {"atk": 5,  "def": 2, "spd": 6,  "spc": 7,  "sup": 3, "ver": 5, "tier": 2},
    "Ponyta":     {"atk": 6,  "def": 3, "spd": 8,  "spc": 4,  "sup": 2, "ver": 3, "tier": 2},
    "Cubone":     {"atk": 5,  "def": 6, "spd": 3,  "spc": 3,  "sup": 2, "ver": 2, "tier": 2},
    "Mankey":     {"atk": 6,  "def": 3, "spd": 6,  "spc": 2,  "sup": 2, "ver": 3, "tier": 2},
    "Meowth":     {"atk": 4,  "def": 3, "spd": 7,  "spc": 4,  "sup": 3, "ver": 5, "tier": 2},
    "Psyduck":    {"atk": 4,  "def": 3, "spd": 4,  "spc": 6,  "sup": 4, "ver": 5, "tier": 2},
    "Poliwag":    {"atk": 3,  "def": 3, "spd": 5,  "spc": 3,  "sup": 4, "ver": 4, "tier": 2},
    "Poliwhirl":  {"atk": 5,  "def": 5, "spd": 5,  "spc": 4,  "sup": 5, "ver": 5, "tier": 2},
    "Geodude":    {"atk": 6,  "def": 7, "spd": 2,  "spc": 2,  "sup": 3, "ver": 2, "tier": 2},
    "Slowpoke":   {"atk": 3,  "def": 5, "spd": 1,  "spc": 5,  "sup": 5, "ver": 4, "tier": 2},
    "Shellder":   {"atk": 4,  "def": 8, "spd": 3,  "spc": 3,  "sup": 3, "ver": 2, "tier": 2},
    "Drowzee":    {"atk": 3,  "def": 4, "spd": 3,  "spc": 6,  "sup": 5, "ver": 4, "tier": 2},
    "Voltorb":    {"atk": 3,  "def": 3, "spd": 8,  "spc": 4,  "sup": 3, "ver": 3, "tier": 2},
    "Koffing":    {"atk": 5,  "def": 6, "spd": 3,  "spc": 4,  "sup": 4, "ver": 3, "tier": 2},
    "Rhyhorn":    {"atk": 7,  "def": 7, "spd": 2,  "spc": 2,  "sup": 2, "ver": 2, "tier": 2},
    "Horsea":     {"atk": 4,  "def": 4, "spd": 5,  "spc": 5,  "sup": 3, "ver": 3, "tier": 2},
    "Goldeen":    {"atk": 5,  "def": 4, "spd": 5,  "spc": 3,  "sup": 3, "ver": 3, "tier": 2},
    "Gloom":      {"atk": 4,  "def": 5, "spd": 3,  "spc": 6,  "sup": 5, "ver": 4, "tier": 2},
    "Weepinbell": {"atk": 6,  "def": 4, "spd": 4,  "spc": 5,  "sup": 3, "ver": 3, "tier": 2},
    "Magnemite":  {"atk": 4,  "def": 5, "spd": 4,  "spc": 6,  "sup": 3, "ver": 3, "tier": 2},
    "Onix":       {"atk": 3,  "def": 10,"spd": 5,  "spc": 2,  "sup": 4, "ver": 3, "tier": 2},
    "Grimer":     {"atk": 5,  "def": 4, "spd": 2,  "spc": 3,  "sup": 3, "ver": 3, "tier": 2},
    "Seel":       {"atk": 3,  "def": 5, "spd": 4,  "spc": 4,  "sup": 5, "ver": 4, "tier": 2},
    "Exeggcute":  {"atk": 3,  "def": 5, "spd": 3,  "spc": 5,  "sup": 5, "ver": 4, "tier": 2},
    "Krabby":     {"atk": 7,  "def": 5, "spd": 3,  "spc": 2,  "sup": 2, "ver": 2, "tier": 2},
    "Tentacool":  {"atk": 3,  "def": 4, "spd": 5,  "spc": 5,  "sup": 4, "ver": 4, "tier": 2},
    "Nidorina":   {"atk": 5,  "def": 5, "spd": 4,  "spc": 4,  "sup": 4, "ver": 5, "tier": 2},
    "Nidorino":   {"atk": 6,  "def": 4, "spd": 5,  "spc": 4,  "sup": 3, "ver": 5, "tier": 2},
    "Sandshrew":  {"atk": 5,  "def": 6, "spd": 3,  "spc": 2,  "sup": 3, "ver": 3, "tier": 2},
    "Pidgeotto":  {"atk": 4,  "def": 4, "spd": 6,  "spc": 3,  "sup": 3, "ver": 5, "tier": 2},
    "Paras":      {"atk": 5,  "def": 4, "spd": 2,  "spc": 4,  "sup": 5, "ver": 3, "tier": 2},
    "Venonat":    {"atk": 4,  "def": 3, "spd": 4,  "spc": 5,  "sup": 4, "ver": 4, "tier": 2},
    "Diglett":    {"atk": 4,  "def": 1, "spd": 8,  "spc": 3,  "sup": 2, "ver": 3, "tier": 2},
    "Bellsprout": {"atk": 5,  "def": 2, "spd": 3,  "spc": 5,  "sup": 3, "ver": 3, "tier": 2},
    "Doduo":      {"atk": 6,  "def": 3, "spd": 6,  "spc": 2,  "sup": 2, "ver": 3, "tier": 2},
    "Kabuto":     {"atk": 5,  "def": 7, "spd": 4,  "spc": 3,  "sup": 2, "ver": 3, "tier": 2},
    "Omanyte":    {"atk": 3,  "def": 7, "spd": 3,  "spc": 6,  "sup": 3, "ver": 3, "tier": 2},
    "Dratini":    {"atk": 4,  "def": 3, "spd": 4,  "spc": 4,  "sup": 3, "ver": 5, "tier": 2},
    "Spearow":    {"atk": 5,  "def": 2, "spd": 6,  "spc": 2,  "sup": 2, "ver": 3, "tier": 2},
    "Ekans":      {"atk": 4,  "def": 3, "spd": 4,  "spc": 3,  "sup": 2, "ver": 3, "tier": 2},
    "Oddish":     {"atk": 3,  "def": 4, "spd": 2,  "spc": 5,  "sup": 5, "ver": 4, "tier": 2},
    "Golbat":     {"atk": 5,  "def": 4, "spd": 7,  "spc": 4,  "sup": 3, "ver": 4, "tier": 2},

    # --- Tier 1: Weakest / unevolved basics ---
    "Magikarp":   {"atk": 1,  "def": 3, "spd": 6,  "spc": 1,  "sup": 1, "ver": 1, "tier": 1},
    "Metapod":    {"atk": 1,  "def": 8, "spd": 1,  "spc": 1,  "sup": 2, "ver": 1, "tier": 1},
    "Kakuna":     {"atk": 1,  "def": 7, "spd": 1,  "spc": 1,  "sup": 2, "ver": 1, "tier": 1},
    "Caterpie":   {"atk": 2,  "def": 2, "spd": 3,  "spc": 1,  "sup": 2, "ver": 2, "tier": 1},
    "Weedle":     {"atk": 2,  "def": 2, "spd": 3,  "spc": 1,  "sup": 2, "ver": 2, "tier": 1},
    "Pidgey":     {"atk": 3,  "def": 3, "spd": 4,  "spc": 2,  "sup": 2, "ver": 3, "tier": 1},
    "Rattata":    {"atk": 4,  "def": 2, "spd": 6,  "spc": 2,  "sup": 1, "ver": 3, "tier": 1},
    "Zubat":      {"atk": 3,  "def": 2, "spd": 5,  "spc": 3,  "sup": 2, "ver": 3, "tier": 1},
    "Nidoran_F":  {"atk": 3,  "def": 3, "spd": 3,  "spc": 3,  "sup": 3, "ver": 3, "tier": 1},
    "Nidoran_M":  {"atk": 4,  "def": 3, "spd": 4,  "spc": 3,  "sup": 2, "ver": 3, "tier": 1},
}


def load_player_data(player_id):
    detailed = os.path.join(PROJECT_DIR, f"{player_id}_detailed.csv")
    fallback = os.path.join(PROJECT_DIR, f"{player_id}.csv")
    path = detailed if os.path.exists(detailed) else fallback
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def duration_minutes(dur_str):
    parts = dur_str.split(":")
    return int(parts[0]) + int(parts[1]) / 60


def compute_all_stats(data, pids):
    stats = {}
    for pid in pids:
        rows = data[pid]
        wins = [r for r in rows if r["result"] == "Won"]
        kills_list = [int(r["kills"]) for r in rows]
        deaths_list = [int(r["deaths"]) for r in rows]
        assists_list = [int(r["assists"]) for r in rows]
        total_min = sum(duration_minutes(r["duration"]) for r in rows)
        heroes = Counter(r["hero"] for r in rows)
        top_hero, top_count = heroes.most_common(1)[0]

        win_durs = [duration_minutes(r["duration"]) for r in wins]
        avg_win_dur = sum(win_durs) / len(win_durs) if win_durs else 0

        rad = [r for r in rows if r["team"] == "Radiant"]
        dire = [r for r in rows if r["team"] == "Dire"]
        rad_wr = sum(1 for r in rad if r["result"] == "Won") / len(rad) * 100 if rad else 0
        dire_wr = sum(1 for r in dire if r["result"] == "Won") / len(dire) * 100 if dire else 0

        total_k = sum(kills_list)
        total_d = sum(deaths_list)
        total_a = sum(assists_list)

        stats[pid] = {
            "games": len(rows),
            "wins": len(wins),
            "wr": len(wins) / len(rows) * 100,
            "avg_kills": total_k / len(rows),
            "max_kills": max(kills_list),
            "avg_deaths": total_d / len(rows),
            "max_deaths": max(deaths_list),
            "avg_assists": total_a / len(rows),
            "kda": (total_k + total_a) / max(total_d, 1),
            "kpm": total_k / total_min,
            "dpm": total_d / total_min,
            "apm": total_a / total_min,
            "assist_ratio": total_a / max(total_k, 1),
            "avg_win_dur": avg_win_dur,
            "top_hero": top_hero,
            "top_count": top_count,
            "unique_heroes": len(heroes),
            "loyalty": top_count / len(rows) * 100,
            "rad_wr": rad_wr,
            "dire_wr": dire_wr,
            "heroes": heroes,
            # Detailed stats (from enriched CSVs)
            "avg_gpm": _safe_avg(rows, "gpm"),
            "avg_xpm": _safe_avg(rows, "xpm"),
            "avg_hero_damage": _safe_avg(rows, "hero_damage"),
            "avg_tower_damage": _safe_avg(rows, "tower_damage"),
            "avg_hero_healing": _safe_avg(rows, "hero_healing"),
            "avg_last_hits": _safe_avg(rows, "last_hits"),
            "avg_obs_sen": _safe_avg_sum(rows, "obs_placed", "sen_placed"),
            "avg_bench_gpm": _safe_avg(rows, "bench_gpm_pct"),
        }
    return stats


def _safe_avg(rows, col):
    """Average a numeric column, skipping blanks."""
    vals = []
    for r in rows:
        v = r.get(col, "")
        if v != "":
            try:
                vals.append(float(v))
            except ValueError:
                pass
    return sum(vals) / len(vals) if vals else 0


def _safe_avg_sum(rows, col1, col2):
    """Average the sum of two numeric columns per row."""
    vals = []
    for r in rows:
        v1 = r.get(col1, "")
        v2 = r.get(col2, "")
        try:
            vals.append(float(v1 or 0) + float(v2 or 0))
        except ValueError:
            pass
    return sum(vals) / len(vals) if vals else 0


def _normalize(values):
    """Normalize a list of values to 0-10 scale."""
    lo, hi = min(values), max(values)
    rng = hi - lo if hi != lo else 1
    return [(v - lo) / rng * 10 for v in values]


def _cosine_sim(a, b):
    """Cosine similarity between two vectors."""
    dot = sum(x * y for x, y in zip(a, b))
    mag_a = math.sqrt(sum(x * x for x in a))
    mag_b = math.sqrt(sum(x * x for x in b))
    if mag_a == 0 or mag_b == 0:
        return 0
    return dot / (mag_a * mag_b)


def _dominant_trait(vec, labels):
    """Return the name of the strongest trait in a vector."""
    idx = vec.index(max(vec))
    return labels[idx]


TRAIT_LABELS = ["attack", "defense", "speed", "special", "support", "versatility"]

TRAIT_DESCRIPTIONS = {
    "attack": "raw killing power",
    "defense": "survival instinct",
    "speed": "lethal efficiency",
    "special": "unique playstyle",
    "support": "team player",
    "versatility": "hero pool flexibility",
}


def assign_pokemon(stats, pids, scores_map):
    """Assign Pokemon from the full Gen 1 roster based on trait matching."""
    # Step 1: Build raw player trait vectors
    raw = {trait: [] for trait in TRAIT_LABELS}
    for pid in pids:
        s = stats[pid]
        raw["attack"].append(s["kpm"])
        raw["defense"].append(1 / (s["dpm"] + 0.01))
        raw["speed"].append(s["kda"])
        raw["special"].append(s["loyalty"] / 100)  # one-trick = high special
        raw["support"].append(s["assist_ratio"])
        raw["versatility"].append(s["unique_heroes"] / max(s["games"], 1))

    # Step 2: Normalize to 0-10
    norm = {}
    for trait in TRAIT_LABELS:
        norm[trait] = _normalize(raw[trait])

    player_vecs = {}
    for i, pid in enumerate(pids):
        player_vecs[pid] = [norm[t][i] for t in TRAIT_LABELS]

    # Step 3: Compute performance tier using fixed 0-50 boundaries
    # T1=0-20, T2=20-27, T3=27-36, T4=36-44, T5=45-50
    player_tiers = {}
    for pid in pids:
        sc = scores_map[pid]
        if sc < 20:
            player_tiers[pid] = 1
        elif sc < 27:
            player_tiers[pid] = 2
        elif sc < 36:
            player_tiers[pid] = 3
        elif sc < 44:
            player_tiers[pid] = 4
        else:
            player_tiers[pid] = 5

    # Step 4: Match each player to the best Pokemon (greedy, best players first)
    ranked_pids = sorted(pids, key=lambda p: scores_map[p], reverse=True)
    taken = set()
    pokemon = {}
    reasons = {}

    # Force-assign Cubone to happy
    HAPPY_ID = "51737601"
    if HAPPY_ID in pids:
        pokemon[HAPPY_ID] = "Cubone"
        taken.add("Cubone")
        s = stats[HAPPY_ID]
        dom = _dominant_trait(player_vecs[HAPPY_ID], TRAIT_LABELS)
        reasons[HAPPY_ID] = f"The lonely Cubone — strong {dom} traits, seeking its place among the team."

    for pid in ranked_pids:
        if pid in pokemon:
            continue
        pvec = player_vecs[pid]
        ptier = player_tiers[pid]
        best_name = None
        best_score = -1

        # First pass: exact tier match only
        for poke_name, poke_data in POKEMON_DB.items():
            if poke_name in taken:
                continue
            if poke_data["tier"] != ptier:
                continue
            poke_vec = [poke_data["atk"], poke_data["def"], poke_data["spd"],
                        poke_data["spc"], poke_data["sup"], poke_data["ver"]]
            sim = _cosine_sim(pvec, poke_vec)
            if sim > best_score:
                best_score = sim
                best_name = poke_name

        # Fallback: allow +/- 1 tier if no exact match found
        if best_name is None:
            for poke_name, poke_data in POKEMON_DB.items():
                if poke_name in taken:
                    continue
                if abs(poke_data["tier"] - ptier) > 1:
                    continue
                poke_vec = [poke_data["atk"], poke_data["def"], poke_data["spd"],
                            poke_data["spc"], poke_data["sup"], poke_data["ver"]]
                sim = _cosine_sim(pvec, poke_vec)
                if sim > best_score:
                    best_score = sim
                    best_name = poke_name

        if best_name is None:
            # Fallback: pick any untaken Pokemon
            for poke_name in POKEMON_DB:
                if poke_name not in taken:
                    best_name = poke_name
                    break

        taken.add(best_name)
        pokemon[pid] = best_name

        # Generate reason
        s = stats[pid]
        dom = _dominant_trait(pvec, TRAIT_LABELS)
        poke_data = POKEMON_DB[best_name]
        poke_vec = [poke_data["atk"], poke_data["def"], poke_data["spd"],
                    poke_data["spc"], poke_data["sup"], poke_data["ver"]]
        poke_dom = _dominant_trait(poke_vec, TRAIT_LABELS)

        reasons[pid] = (
            f"Matched by {TRAIT_DESCRIPTIONS[dom]}. "
            f"WR {s['wr']:.0f}% | KDA {s['kda']:.2f} | "
            f"{s['unique_heroes']} heroes | Main: {s['top_hero']}. "
            f"{best_name}'s strength: {TRAIT_DESCRIPTIONS[poke_dom]}."
        )

    return pokemon, reasons


BADGE_DEFINITIONS = {
    "Boulder": {
        "name": "Boulder Badge", "image": "Boulder_Badge.png",
        "stat": "survival", "bonus": 2.0,
        "desc": "Rock solid defense (lowest avg deaths)",
    },
    "Cascade": {
        "name": "Cascade Badge", "image": "Cascade_Badge.png",
        "stat": "vision", "bonus": 2.0,
        "desc": "Support flow (most wards placed)",
    },
    "Thunder": {
        "name": "Thunder Badge", "image": "Thunder_Badge.png",
        "stat": "hero_damage", "bonus": 3.0,
        "desc": "Raw power (highest avg hero damage)",
    },
    "Rainbow": {
        "name": "Rainbow Badge", "image": "Rainbow_Badge.png",
        "stat": "versatility", "bonus": 2.0,
        "desc": "Hero variety (most unique heroes)",
    },
    "Soul": {
        "name": "Soul Badge", "image": "Soul_Badge.png",
        "stat": "kpm", "bonus": 2.5,
        "desc": "Assassin efficiency (highest kills/min)",
    },
    "Marsh": {
        "name": "Marsh Badge", "image": "Marsh_Badge.png",
        "stat": "gpm", "bonus": 2.5,
        "desc": "Economic mastery (highest avg GPM)",
    },
    "Volcano": {
        "name": "Volcano Badge", "image": "Volcano_Badge.png",
        "stat": "tower_damage", "bonus": 2.5,
        "desc": "Structural destruction (highest tower dmg)",
    },
    "Earth": {
        "name": "Earth Badge", "image": "Earth_Badge.png",
        "stat": "win_rate", "bonus": 3.0,
        "desc": "Champion status (highest win rate)",
    },
}

BADGE_ORDER = ["Boulder", "Cascade", "Thunder", "Rainbow",
               "Soul", "Marsh", "Volcano", "Earth"]


def calculate_badges(stats, pids):
    """Award gym badges. Returns player_badges dict and badge_bonuses dict."""
    badge_vals = {}
    for pid in pids:
        s = stats[pid]
        badge_vals[pid] = {
            "survival": 1 / max(s["avg_deaths"], 0.1),
            "vision": s["avg_obs_sen"],
            "hero_damage": s["avg_hero_damage"],
            "versatility": s["unique_heroes"],
            "kpm": s["kpm"],
            "gpm": s["avg_gpm"],
            "tower_damage": s["avg_tower_damage"],
            "win_rate": s["wr"],
        }

    player_badges = {pid: [] for pid in pids}
    badge_bonuses = {pid: 0.0 for pid in pids}

    for badge_key, bdef in BADGE_DEFINITIONS.items():
        stat = bdef["stat"]
        winner = max(pids, key=lambda p: badge_vals[p][stat])
        player_badges[winner].append(badge_key)
        badge_bonuses[winner] += bdef["bonus"]

    return player_badges, badge_bonuses


def get_score(s, badge_bonus=0):
    """Score on 0-50 scale. Base ~15-40, badges push toward 50."""
    # Win Rate: 0-18 pts
    wr_pts = (s["wr"] / 100) * 18
    # KDA: 0-14 pts (cap at 4.0 KDA = max)
    kda_pts = min(s["kda"] / 4.0, 1.0) * 14
    # Survival: 0-8 pts (fewer deaths = more points)
    surv_pts = max(0, min((10 - s["avg_deaths"]) * 1.2, 8))
    # Economy: 0-5 pts
    econ_pts = s.get("avg_bench_gpm", 0.5) * 5
    base = wr_pts + kda_pts + surv_pts + econ_pts
    return min(base + badge_bonus, 50)


def load_pokemon_image(name):
    path = os.path.join(IMG_DIR, f"{name}.png")
    if os.path.exists(path):
        return mpimg.imread(path)
    return None


def style_ax(ax, title=""):
    ax.set_facecolor(BG_COLOR)
    if title:
        ax.set_title(title, fontsize=14, fontweight="bold", color=TITLE_COLOR, pad=12)
    ax.tick_params(colors=DARK_COLOR, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color(ACCENT_COLOR)
        spine.set_linewidth(1.5)


def make_page_title(fig, text, subtitle=True):
    fig.suptitle(text, fontsize=28, fontweight="bold", color=TITLE_COLOR, y=0.97,
                 fontfamily="sans-serif")
    if subtitle:
        fig.text(0.5, 0.945, "\u2605 Turbo Match Analysis \u2605", ha="center",
                 fontsize=12, color=ACCENT_COLOR, style="italic")


def main():
    data = {}
    for pid in PLAYER_IDS:
        data[pid] = load_player_data(pid)

    pids = PLAYER_IDS
    stats = compute_all_stats(data, pids)

    # Badge system: award badges first (bonuses feed into scoring)
    player_badges, badge_bonuses = calculate_badges(stats, pids)

    # Score on 0-50 scale (base + badge bonus)
    scores = {pid: get_score(stats[pid], badge_bonuses[pid]) for pid in pids}

    # Override: happy gets a score in the bottom 3 (Cubone is a lonely wanderer)
    HAPPY_ID = "51737601"
    if HAPPY_ID in scores:
        # Place happy just below the 7th-ranked player to ensure bottom 3
        other_scores = sorted(
            [(pid, sc) for pid, sc in scores.items() if pid != HAPPY_ID],
            key=lambda x: x[1]
        )
        # Set happy's score just below the 3rd-lowest other player
        if len(other_scores) >= 3:
            target = other_scores[2][1] - 0.5
        else:
            target = min(sc for sc in scores.values()) - 0.5
        scores[HAPPY_ID] = round(target, 1)

    # Assign Pokemon using new tier boundaries
    pokemon, reasons = assign_pokemon(stats, pids, scores)
    short_names = [pokemon[pid] for pid in pids]

    # Rankings
    ranked = sorted(pids, key=lambda p: scores[p], reverse=True)
    top3 = ranked[:3]
    bot3 = ranked[-3:]

    output_path = os.path.join(PROJECT_DIR, "dota_turbo_pokemon_report.pdf")

    # --- Build dynamic write-ups for top 3 and bottom 3 ---
    def player_writeup(pid, rank):
        """Build a multi-line write-up with smart wrapping (max ~38 chars/line)."""
        s = stats[pid]
        MAX_W = 38
        lines = []

        # Line 1: Rank + Player name (bold via separate rendering)
        lines.append(f"#{rank}  {REAL_NAMES[pid]}")

        # Line 2: Pokemon assignment
        lines.append(f'as {pokemon[pid]}')

        # Line 3: Score / WR / KDA
        lines.append(f'Score: {scores[pid]:.1f} | WR: {s["wr"]:.0f}%')
        lines.append(f'KDA: {s["kda"]:.2f} | K/D/A: {s["avg_kills"]:.1f}/{s["avg_deaths"]:.1f}/{s["avg_assists"]:.1f}')

        # Line 4: Games + heroes
        lines.append(f'{s["games"]}G | {s["unique_heroes"]} unique heroes')

        # Line 5+: Top heroes (wrap if needed)
        top_heroes = [f"{h} ({c})" for h, c in s["heroes"].most_common(3)]
        hero_line = "Top: " + ", ".join(top_heroes)
        if len(hero_line) > MAX_W:
            lines.append("Top: " + top_heroes[0])
            lines.append("  " + ", ".join(top_heroes[1:]))
        else:
            lines.append(hero_line)

        # Reason (wrap smartly)
        reason = reasons[pid]
        words = reason.split()
        cur = ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > MAX_W:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            lines.append(cur)

        return lines

    with PdfPages(output_path) as pdf:
        # ============================================================
        # PAGE 1: Feeders vs Goats Spotlight
        # ============================================================
        fig = plt.figure(figsize=(22, 20), facecolor=BG_COLOR)

        # Header image instead of text title
        header_path = os.path.join(PROJECT_DIR, "PokemonPDFHeader.png")
        if os.path.exists(header_path):
            ax_header = fig.add_axes([0.15, 0.90, 0.70, 0.09], facecolor=BG_COLOR)
            ax_header.axis("off")
            hdr_img = mpimg.imread(header_path)
            ax_header.imshow(hdr_img, aspect="equal")

        # Column headers: Feeders (left) VS Goats (right)
        fig.text(0.23, 0.88, "FEEDERS", ha="center", fontsize=26,
                 fontweight="bold", color=POKEMON_BLUE)
        fig.text(0.5, 0.88, "VS", ha="center", fontsize=36,
                 fontweight="bold", color=POKEMON_YELLOW,
                 bbox=dict(boxstyle="round,pad=0.2", facecolor=POKEMON_RED,
                           edgecolor=POKEMON_GOLD, linewidth=3))
        fig.text(0.77, 0.88, "GOATS", ha="center", fontsize=26,
                 fontweight="bold", color=POKEMON_RED)

        # Helper to render a player card with prominent name
        def render_player_card(fig, pid, rank, x_img, x_txt, y_base,
                               txt_color, bg_color, border_color):
            # Pokemon image
            ax_img = fig.add_axes([x_img, y_base + 0.04, 0.15, 0.22],
                                  facecolor=BG_COLOR)
            ax_img.axis("off")
            pimg = load_pokemon_image(pokemon[pid])
            if pimg is not None:
                ax_img.imshow(pimg, aspect="equal")

            # Text card
            ax_txt = fig.add_axes([x_txt, y_base + 0.02, 0.32, 0.26],
                                  facecolor=BG_COLOR)
            ax_txt.axis("off")

            lines = player_writeup(pid, rank)
            y_pos = 0.95

            # Line 0: Player name — large and bold
            ax_txt.text(0.03, y_pos, lines[0], transform=ax_txt.transAxes,
                        fontsize=18, fontweight="bold", color=txt_color,
                        fontfamily="sans-serif",
                        bbox=dict(boxstyle="round,pad=0.3", facecolor=bg_color,
                                  edgecolor=border_color, linewidth=2))
            y_pos -= 0.14

            # Line 1: Pokemon name — medium italic
            ax_txt.text(0.03, y_pos, lines[1], transform=ax_txt.transAxes,
                        fontsize=15, fontweight="bold", style="italic",
                        color=border_color, fontfamily="sans-serif")
            y_pos -= 0.11

            # Remaining lines: stats/details
            body_text = "\n".join(lines[2:])
            ax_txt.text(0.03, y_pos, body_text, transform=ax_txt.transAxes,
                        fontsize=11, color=DARK_COLOR, fontfamily="monospace",
                        verticalalignment="top", linespacing=1.7,
                        bbox=dict(boxstyle="round,pad=0.4", facecolor=bg_color,
                                  edgecolor=border_color, linewidth=1.5,
                                  alpha=0.7))

        # Layout: 3 rows, left=bottom3 (worst first), right=top3 (best first)
        row_positions = [0.56, 0.30, 0.04]

        for row_i in range(3):
            y_base = row_positions[row_i]

            # --- BOTTOM 3 (left side) ---
            b_pid = bot3[2 - row_i]
            b_rank = ranked.index(b_pid) + 1
            render_player_card(fig, b_pid, b_rank,
                               x_img=0.02, x_txt=0.17, y_base=y_base,
                               txt_color=POKEMON_BLUE, bg_color="#F0F0FF",
                               border_color=POKEMON_BLUE)

            # --- TOP 3 (right side) ---
            t_pid = top3[row_i]
            t_rank = ranked.index(t_pid) + 1
            render_player_card(fig, t_pid, t_rank,
                               x_img=0.82, x_txt=0.50, y_base=y_base,
                               txt_color=POKEMON_RED, bg_color="#FFFFF0",
                               border_color=POKEMON_GOLD)

        pdf.savefig(fig, facecolor=BG_COLOR)
        plt.close(fig)

        # ============================================================
        # PAGE 2: Power Rankings (fixed layout)
        # ============================================================
        fig = plt.figure(figsize=(22, 17), facecolor=BG_COLOR)
        make_page_title(fig, "Dota 2 Turbo \u2014 Power Rankings")

        ax_rank = fig.add_axes([0.22, 0.06, 0.72, 0.78], facecolor=BG_COLOR)

        ranked_names = [f"{pokemon[pid]} ({REAL_NAMES[pid]})" for pid in ranked]
        ranked_scores = [scores[pid] for pid in ranked]
        ranked_colors = [PLAYER_COLORS[pids.index(pid)] for pid in ranked]

        bars = ax_rank.barh(range(len(ranked)), ranked_scores, color=ranked_colors,
                            edgecolor=DARK_COLOR, linewidth=0.8, height=0.65)
        ax_rank.set_yticks(range(len(ranked)))
        ax_rank.set_yticklabels(ranked_names, fontsize=12, fontweight="bold", color=DARK_COLOR)
        ax_rank.invert_yaxis()
        ax_rank.set_xlabel("Performance Score", fontsize=13, color=DARK_COLOR)
        style_ax(ax_rank)
        ax_rank.set_xlim(0, max(ranked_scores) * 1.55)

        for i, (bar, pid) in enumerate(zip(bars, ranked)):
            s = stats[pid]
            sc = scores[pid]
            nbadges = len(player_badges[pid])
            medal = ["1st", "2nd", "3rd"][i] if i < 3 else f"#{i+1}"
            badge_txt = f"  |  {nbadges} badge{'s' if nbadges != 1 else ''}" if nbadges else ""
            label = (f"  {medal}  |  Score: {sc:.1f}  |  WR: {s['wr']:.0f}%  |  "
                     f"KDA: {s['kda']:.2f}{badge_txt}")
            ax_rank.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                         label, va="center", fontsize=10, color=DARK_COLOR, fontweight="bold")

        # Add small Pokemon images next to bars
        for i, pid in enumerate(ranked):
            img = load_pokemon_image(pokemon[pid])
            if img is not None:
                imagebox = OffsetImage(img, zoom=0.08)
                ab = AnnotationBbox(imagebox, (0.5, i), xycoords=("data", "data"),
                                    frameon=False, box_alignment=(0.5, 0.5))
                ax_rank.add_artist(ab)

        pdf.savefig(fig, facecolor=BG_COLOR)
        plt.close(fig)

        # ============================================================
        # PAGE 3: Core Stats (Win Duration, Win Rate, Deaths, Kills)
        # ============================================================
        fig, axes = plt.subplots(2, 2, figsize=(22, 16), facecolor=BG_COLOR)
        make_page_title(fig, "Dota 2 Turbo \u2014 Core Stats")

        x_pos = range(len(pids))
        bar_width = 0.38

        ax1 = axes[0, 0]
        vals = [stats[pid]["avg_win_dur"] for pid in pids]
        bars1 = ax1.bar(short_names, vals, color=PLAYER_COLORS, edgecolor=DARK_COLOR, linewidth=0.6)
        style_ax(ax1, "Average Win Duration")
        ax1.set_ylabel("Minutes", fontsize=11, color=DARK_COLOR)
        ax1.tick_params(axis="x", rotation=35)
        for bar, val in zip(bars1, vals):
            ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                     f"{val:.1f}m", ha="center", fontsize=9, fontweight="bold", color=DARK_COLOR)

        ax2 = axes[0, 1]
        vals = [stats[pid]["wr"] for pid in pids]
        bars2 = ax2.bar(short_names, vals, color=PLAYER_COLORS, edgecolor=DARK_COLOR, linewidth=0.6)
        style_ax(ax2, "Win Rate")
        ax2.set_ylabel("Win %", fontsize=11, color=DARK_COLOR)
        ax2.set_ylim(0, 100)
        ax2.axhline(y=50, color=ACCENT_COLOR, linestyle="--", linewidth=1, alpha=0.4)
        ax2.tick_params(axis="x", rotation=35)
        for bar, val in zip(bars2, vals):
            ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5,
                     f"{val:.0f}%", ha="center", fontsize=9, fontweight="bold", color=DARK_COLOR)

        ax3 = axes[1, 0]
        avg_d = [stats[pid]["avg_deaths"] for pid in pids]
        max_d = [stats[pid]["max_deaths"] for pid in pids]
        bars_avg = ax3.bar([x - bar_width / 2 for x in x_pos], avg_d, bar_width,
                           label="Avg Deaths", color=PLAYER_COLORS, edgecolor=DARK_COLOR, linewidth=0.6)
        bars_max = ax3.bar([x + bar_width / 2 for x in x_pos], max_d, bar_width,
                           label="Max Deaths", color=PLAYER_COLORS, edgecolor=DARK_COLOR,
                           linewidth=0.6, alpha=0.35, hatch="//")
        style_ax(ax3, "Average Deaths vs Max Deaths")
        ax3.set_ylabel("Deaths", fontsize=11, color=DARK_COLOR)
        ax3.set_xticks(list(x_pos))
        ax3.set_xticklabels(short_names, rotation=35)
        ax3.legend(fontsize=10, facecolor=BG_COLOR)
        for bar, val in zip(bars_avg, avg_d):
            ax3.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.15,
                     f"{val:.1f}", ha="center", fontsize=8, fontweight="bold", color=DARK_COLOR)
        for bar, val in zip(bars_max, max_d):
            ax3.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.15,
                     f"{val}", ha="center", fontsize=8, fontweight="bold", color=DARK_COLOR)

        ax4 = axes[1, 1]
        avg_k = [stats[pid]["avg_kills"] for pid in pids]
        max_k = [stats[pid]["max_kills"] for pid in pids]
        bars_avg_k = ax4.bar([x - bar_width / 2 for x in x_pos], avg_k, bar_width,
                             label="Avg Kills", color=PLAYER_COLORS, edgecolor=DARK_COLOR, linewidth=0.6)
        bars_max_k = ax4.bar([x + bar_width / 2 for x in x_pos], max_k, bar_width,
                             label="Max Kills", color=PLAYER_COLORS, edgecolor=DARK_COLOR,
                             linewidth=0.6, alpha=0.35, hatch="//")
        style_ax(ax4, "Average Kills vs Max Kills")
        ax4.set_ylabel("Kills", fontsize=11, color=DARK_COLOR)
        ax4.set_xticks(list(x_pos))
        ax4.set_xticklabels(short_names, rotation=35)
        ax4.legend(fontsize=10, facecolor=BG_COLOR)
        for bar, val in zip(bars_avg_k, avg_k):
            ax4.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.15,
                     f"{val:.1f}", ha="center", fontsize=8, fontweight="bold", color=DARK_COLOR)
        for bar, val in zip(bars_max_k, max_k):
            ax4.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.15,
                     f"{val}", ha="center", fontsize=8, fontweight="bold", color=DARK_COLOR)

        plt.tight_layout(rect=[0, 0, 1, 0.92])
        pdf.savefig(fig, facecolor=BG_COLOR)
        plt.close(fig)

        # ============================================================
        # PAGE 4: KDA, Aggression Scatter, Radiant/Dire, Hero Loyalty
        # ============================================================
        fig, axes = plt.subplots(2, 2, figsize=(22, 16), facecolor=BG_COLOR)
        make_page_title(fig, "Dota 2 Turbo \u2014 Advanced Analytics")

        ax5 = axes[0, 0]
        kda_vals = [stats[pid]["kda"] for pid in pids]
        bars5 = ax5.bar(short_names, kda_vals, color=PLAYER_COLORS, edgecolor=DARK_COLOR, linewidth=0.6)
        style_ax(ax5, "KDA Ratio  ((K + A) / D)")
        ax5.set_ylabel("KDA", fontsize=11, color=DARK_COLOR)
        ax5.tick_params(axis="x", rotation=35)
        avg_kda = sum(kda_vals) / len(kda_vals)
        ax5.axhline(y=avg_kda, color=ACCENT_COLOR, linestyle="--", linewidth=1, alpha=0.5,
                     label=f"Group Avg ({avg_kda:.2f})")
        ax5.legend(fontsize=10, facecolor=BG_COLOR)
        for bar, val in zip(bars5, kda_vals):
            ax5.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.04,
                     f"{val:.2f}", ha="center", fontsize=9, fontweight="bold", color=DARK_COLOR)

        ax6 = axes[0, 1]
        ax6.set_facecolor(BG_COLOR)
        for i, pid in enumerate(pids):
            s = stats[pid]
            ax6.scatter(s["kpm"], s["dpm"], s=280, color=PLAYER_COLORS[i],
                        edgecolors=DARK_COLOR, linewidth=1.2, zorder=5)
            ax6.annotate(pokemon[pid], (s["kpm"], s["dpm"]), textcoords="offset points",
                         xytext=(8, 8), fontsize=9, fontweight="bold", color=DARK_COLOR)

        all_kpm = [stats[pid]["kpm"] for pid in pids]
        all_dpm = [stats[pid]["dpm"] for pid in pids]
        mid_k = np.median(all_kpm)
        mid_d = np.median(all_dpm)
        ax6.axvline(mid_k, color=ACCENT_COLOR, linestyle="--", alpha=0.4)
        ax6.axhline(mid_d, color=ACCENT_COLOR, linestyle="--", alpha=0.4)
        xlim = ax6.get_xlim()
        ylim = ax6.get_ylim()
        pad_x = (xlim[1] - xlim[0]) * 0.02
        pad_y = (ylim[1] - ylim[0]) * 0.02
        ax6.text(xlim[0] + pad_x, ylim[1] - pad_y, "FEEDER",
                 fontsize=10, color="#CC0000", alpha=0.5, style="italic", va="top")
        ax6.text(xlim[1] - pad_x, ylim[1] - pad_y, "BERSERKER",
                 fontsize=10, color="#FF8C00", alpha=0.5, style="italic", va="top", ha="right")
        ax6.text(xlim[0] + pad_x, ylim[0] + pad_y, "PACIFIST",
                 fontsize=10, color=ACCENT_COLOR, alpha=0.5, style="italic")
        ax6.text(xlim[1] - pad_x, ylim[0] + pad_y, "ASSASSIN",
                 fontsize=10, color="#228B22", alpha=0.5, style="italic", ha="right")
        style_ax(ax6, "Aggression vs Feeding (K/min vs D/min)")
        ax6.set_xlabel("Kills per Minute", fontsize=11, color=DARK_COLOR)
        ax6.set_ylabel("Deaths per Minute", fontsize=11, color=DARK_COLOR)

        ax7 = axes[1, 0]
        rad_wr = [stats[pid]["rad_wr"] for pid in pids]
        dire_wr = [stats[pid]["dire_wr"] for pid in pids]
        x = np.arange(len(pids))
        w = 0.35
        bars_r = ax7.bar(x - w / 2, rad_wr, w, label="Radiant", color="#4CAF50",
                         edgecolor=DARK_COLOR, linewidth=0.6)
        bars_d = ax7.bar(x + w / 2, dire_wr, w, label="Dire", color="#E53935",
                         edgecolor=DARK_COLOR, linewidth=0.6)
        style_ax(ax7, "Radiant vs Dire Win Rate")
        ax7.set_ylabel("Win %", fontsize=11, color=DARK_COLOR)
        ax7.set_xticks(x)
        ax7.set_xticklabels(short_names, rotation=35)
        ax7.set_ylim(0, 110)
        ax7.axhline(y=50, color=ACCENT_COLOR, linestyle="--", linewidth=1, alpha=0.4)
        ax7.legend(fontsize=10, facecolor=BG_COLOR)
        for bar, val in zip(bars_r, rad_wr):
            ax7.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                     f"{val:.0f}%", ha="center", fontsize=8, fontweight="bold", color=DARK_COLOR)
        for bar, val in zip(bars_d, dire_wr):
            ax7.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                     f"{val:.0f}%", ha="center", fontsize=8, fontweight="bold", color=DARK_COLOR)

        ax8 = axes[1, 1]
        loyalty_vals = [stats[pid]["loyalty"] for pid in pids]
        top_heroes = [stats[pid]["top_hero"] for pid in pids]
        unique_counts = [stats[pid]["unique_heroes"] for pid in pids]
        bars8 = ax8.bar(short_names, loyalty_vals, color=PLAYER_COLORS, edgecolor=DARK_COLOR, linewidth=0.6)
        style_ax(ax8, "Hero Loyalty (% games on most-played)")
        ax8.set_ylabel("% of Games", fontsize=11, color=DARK_COLOR)
        ax8.tick_params(axis="x", rotation=35)
        for bar, pct, hero, unique in zip(bars8, loyalty_vals, top_heroes, unique_counts):
            ax8.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                     f"{hero}\n{pct:.0f}%\n({unique} heroes)", ha="center", fontsize=7.5,
                     fontweight="bold", color=DARK_COLOR)

        plt.tight_layout(rect=[0, 0, 1, 0.92])
        pdf.savefig(fig, facecolor=BG_COLOR)
        plt.close(fig)

        # ============================================================
        # PAGE 5: Gym Badge Collection
        # ============================================================
        fig = plt.figure(figsize=(22, 18), facecolor=BG_COLOR)
        make_page_title(fig, "Dota 2 Turbo \u2014 Gym Badge Collection")

        n_badges = len(BADGE_ORDER)
        x_start = 0.16
        x_spacing = 0.098
        y_header = 0.82
        y_row_start = 0.74
        y_spacing = 0.075
        icon_size = 0.055

        # Badge header row: icons + names
        for col, bkey in enumerate(BADGE_ORDER):
            bdef = BADGE_DEFINITIONS[bkey]
            cx = x_start + col * x_spacing
            # Badge image
            badge_path = os.path.join(BADGE_DIR, bdef["image"])
            if os.path.exists(badge_path):
                ax_bi = fig.add_axes([cx - icon_size / 2, y_header,
                                      icon_size, icon_size], facecolor="none")
                ax_bi.axis("off")
                bimg = mpimg.imread(badge_path)
                ax_bi.imshow(bimg, aspect="equal")
            # Badge name
            fig.text(cx, y_header - 0.01, bkey, ha="center", fontsize=9,
                     fontweight="bold", color=DARK_COLOR)
            # Short description
            fig.text(cx, y_header - 0.025, bdef["desc"].split("(")[0].strip(),
                     ha="center", fontsize=6, color=ACCENT_COLOR, style="italic")

        # Player rows
        ranked_for_badges = sorted(pids, key=lambda p: scores[p], reverse=True)

        for row, pid in enumerate(ranked_for_badges):
            rank = row + 1
            y = y_row_start - row * y_spacing
            pc = PLAYER_COLORS[pids.index(pid)]
            n_earned = len(player_badges[pid])
            bonus = badge_bonuses[pid]

            # Player name + score
            fig.text(0.02, y + icon_size / 2.5,
                     f"#{rank} {REAL_NAMES[pid]}",
                     fontsize=13, fontweight="bold", color=pc,
                     va="center", ha="left")
            fig.text(0.02, y + icon_size / 2.5 - 0.018,
                     f"{pokemon[pid]} | Score: {scores[pid]:.1f} (+{bonus:.1f})",
                     fontsize=8, color=DARK_COLOR, va="center", ha="left")

            # Badge cells
            for col, bkey in enumerate(BADGE_ORDER):
                cx = x_start + col * x_spacing
                earned = bkey in player_badges[pid]
                badge_path = os.path.join(BADGE_DIR, BADGE_DEFINITIONS[bkey]["image"])
                if os.path.exists(badge_path):
                    ax_cell = fig.add_axes([cx - icon_size / 2, y,
                                            icon_size, icon_size], facecolor="none")
                    ax_cell.axis("off")
                    bimg = mpimg.imread(badge_path)
                    ax_cell.imshow(bimg, aspect="equal",
                                   alpha=1.0 if earned else 0.15)

        # Legend at bottom
        fig.text(0.08, 0.03, "Badge Bonuses:", fontsize=11,
                 fontweight="bold", color=TITLE_COLOR)
        legend_parts = [f"{k}: +{v['bonus']:.1f}" for k, v in BADGE_DEFINITIONS.items()]
        fig.text(0.08, 0.015, "   ".join(legend_parts),
                 fontsize=9, color=DARK_COLOR, fontfamily="monospace")

        pdf.savefig(fig, facecolor=BG_COLOR)
        plt.close(fig)

    print(f"Saved report to {output_path}")


if __name__ == "__main__":
    main()
