"""Download all 150 Gen 1 Pokemon images from pokemon.com."""
import os
import urllib.request
import time

IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pokemon_img")
os.makedirs(IMG_DIR, exist_ok=True)

# All 150 Gen 1 Pokemon in Pokedex order
GEN1_POKEMON = [
    "Bulbasaur", "Ivysaur", "Venusaur", "Charmander", "Charmeleon",
    "Charizard", "Squirtle", "Wartortle", "Blastoise", "Caterpie",
    "Metapod", "Butterfree", "Weedle", "Kakuna", "Beedrill",
    "Pidgey", "Pidgeotto", "Pidgeot", "Rattata", "Raticate",
    "Spearow", "Fearow", "Ekans", "Arbok", "Pikachu",
    "Raichu", "Sandshrew", "Sandslash", "Nidoran_F", "Nidorina",
    "Nidoqueen", "Nidoran_M", "Nidorino", "Nidoking", "Clefairy",
    "Clefable", "Vulpix", "Ninetales", "Jigglypuff", "Wigglytuff",
    "Zubat", "Golbat", "Oddish", "Gloom", "Vileplume",
    "Paras", "Parasect", "Venonat", "Venomoth", "Diglett",
    "Dugtrio", "Meowth", "Persian", "Psyduck", "Golduck",
    "Mankey", "Primeape", "Growlithe", "Arcanine", "Poliwag",
    "Poliwhirl", "Poliwrath", "Abra", "Kadabra", "Alakazam",
    "Machop", "Machoke", "Machamp", "Bellsprout", "Weepinbell",
    "Victreebel", "Tentacool", "Tentacruel", "Geodude", "Graveler",
    "Golem", "Ponyta", "Rapidash", "Slowpoke", "Slowbro",
    "Magnemite", "Magneton", "Farfetchd", "Doduo", "Dodrio",
    "Seel", "Dewgong", "Grimer", "Muk", "Shellder",
    "Cloyster", "Gastly", "Haunter", "Gengar", "Onix",
    "Drowzee", "Hypno", "Krabby", "Kingler", "Voltorb",
    "Electrode", "Exeggcute", "Exeggutor", "Cubone", "Marowak",
    "Hitmonlee", "Hitmonchan", "Lickitung", "Koffing", "Weezing",
    "Rhyhorn", "Rhydon", "Chansey", "Tangela", "Kangaskhan",
    "Horsea", "Seadra", "Goldeen", "Seaking", "Staryu",
    "Starmie", "Mr_Mime", "Scyther", "Jynx", "Electabuzz",
    "Magmar", "Pinsir", "Tauros", "Magikarp", "Gyarados",
    "Lapras", "Ditto", "Eevee", "Vaporeon", "Jolteon",
    "Flareon", "Porygon", "Omanyte", "Omastar", "Kabuto",
    "Kabutops", "Aerodactyl", "Snorlax", "Articuno", "Zapdos",
    "Moltres", "Dratini", "Dragonair", "Dragonite", "Mewtwo",
    "Mew",
]

URL_TEMPLATE = "https://www.pokemon.com/static-assets/content-assets/cms2/img/pokedex/full/{:03d}.png"

downloaded = 0
skipped = 0
failed = 0

for i, name in enumerate(GEN1_POKEMON, start=1):
    dest = os.path.join(IMG_DIR, f"{name}.png")
    if os.path.exists(dest):
        skipped += 1
        continue
    url = URL_TEMPLATE.format(i)
    try:
        urllib.request.urlretrieve(url, dest)
        downloaded += 1
        print(f"[{i:3d}/150] Downloaded {name}")
    except Exception as e:
        failed += 1
        print(f"[{i:3d}/150] FAILED {name}: {e}")
    # Small delay to be respectful
    if downloaded % 10 == 0:
        time.sleep(0.5)

print(f"\nDone! Downloaded: {downloaded}, Skipped (already exist): {skipped}, Failed: {failed}")
