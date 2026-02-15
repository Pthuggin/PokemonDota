"""
Fetch detailed match data from OpenDota API for all players.

Reads match_ids from existing player CSVs, calls /matches/{id} for each unique
match, and writes enriched CSVs with items, economy, damage, support stats, etc.

Rate limit: 60 requests/min (free tier). Script auto-throttles to stay within.
"""

import csv
import json
import os
import time
import urllib.request
import urllib.error

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

PLAYER_IDS = [
    "113635720", "297162326", "85654513", "73906393", "51737601",
    "64930541", "170584384", "87230997", "342866311", "74330933",
]

API_BASE = "https://api.opendota.com/api"
HEADERS = {"User-Agent": "PokeMonPDF/1.0"}
CACHE_DIR = os.path.join(PROJECT_DIR, "match_cache")
RATE_LIMIT_DELAY = 1.05  # seconds between requests (safe for 60/min)


def api_get(endpoint):
    """GET request to OpenDota API with rate limiting and retries."""
    url = f"{API_BASE}{endpoint}"
    req = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(3):
        try:
            resp = urllib.request.urlopen(req, timeout=30)
            return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = 10 * (attempt + 1)
                print(f"  Rate limited, waiting {wait}s...")
                time.sleep(wait)
            elif e.code == 404:
                print(f"  404 for {endpoint}, skipping")
                return None
            else:
                print(f"  HTTP {e.code} for {endpoint}, retry {attempt+1}/3")
                time.sleep(5)
        except Exception as e:
            print(f"  Error: {e}, retry {attempt+1}/3")
            time.sleep(5)
    return None


def load_constants():
    """Fetch item and hero ID-to-name mappings."""
    print("Fetching item constants...")
    items_raw = api_get("/constants/items")
    time.sleep(RATE_LIMIT_DELAY)
    id_to_item = {}
    if items_raw:
        for name, data in items_raw.items():
            if "id" in data:
                id_to_item[data["id"]] = data.get("dname", name)

    print("Fetching hero constants...")
    heroes_raw = api_get("/constants/heroes")
    time.sleep(RATE_LIMIT_DELAY)
    id_to_hero = {}
    if heroes_raw:
        for hid, data in heroes_raw.items():
            id_to_hero[int(hid)] = data.get("localized_name", hid)

    return id_to_item, id_to_hero


def get_all_match_ids():
    """Read all unique match_ids from existing player CSVs."""
    all_ids = set()
    player_matches = {}  # match_id -> set of account_ids in that match
    for pid in PLAYER_IDS:
        path = os.path.join(PROJECT_DIR, f"{pid}.csv")
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                mid = row["match_id"]
                all_ids.add(mid)
                player_matches.setdefault(mid, set()).add(pid)
    return sorted(all_ids), player_matches


def fetch_match(match_id):
    """Fetch match details, using file cache if available."""
    cache_path = os.path.join(CACHE_DIR, f"{match_id}.json")
    if os.path.exists(cache_path):
        with open(cache_path, encoding="utf-8") as f:
            return json.load(f)

    data = api_get(f"/matches/{match_id}")
    if data:
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(data, f)
    return data


def extract_player_data(match_data, account_id, id_to_item, id_to_hero):
    """Extract the enriched fields for a specific player from match data."""
    account_id_int = int(account_id)
    for p in match_data.get("players", []):
        if p.get("account_id") == account_id_int:
            # Resolve item IDs to names
            items = []
            for i in range(6):
                iid = p.get(f"item_{i}", 0)
                items.append(id_to_item.get(iid, "") if iid else "")
            backpack = []
            for i in range(3):
                iid = p.get(f"backpack_{i}", 0)
                backpack.append(id_to_item.get(iid, "") if iid else "")
            neutral_id = p.get("item_neutral", 0)
            neutral_item = id_to_item.get(neutral_id, "") if neutral_id else ""

            return {
                # Items
                "item_0": items[0],
                "item_1": items[1],
                "item_2": items[2],
                "item_3": items[3],
                "item_4": items[4],
                "item_5": items[5],
                "backpack_0": backpack[0],
                "backpack_1": backpack[1],
                "backpack_2": backpack[2],
                "neutral_item": neutral_item,
                # Economy
                "gpm": p.get("gold_per_min", ""),
                "xpm": p.get("xp_per_min", ""),
                "net_worth": p.get("net_worth", ""),
                "total_gold": p.get("total_gold", ""),
                "gold_spent": p.get("gold_spent", ""),
                "level": p.get("level", ""),
                # Combat
                "hero_damage": p.get("hero_damage", ""),
                "tower_damage": p.get("tower_damage", ""),
                "hero_healing": p.get("hero_healing", ""),
                "last_hits": p.get("last_hits", ""),
                "denies": p.get("denies", ""),
                # Support
                "obs_placed": p.get("obs_placed", ""),
                "sen_placed": p.get("sen_placed", ""),
                "camps_stacked": p.get("camps_stacked", ""),
                "stuns": p.get("stuns", ""),
                # Lane
                "lane": p.get("lane", ""),
                "lane_role": p.get("lane_role", ""),
                # Performance
                "actions_per_min": p.get("actions_per_min", ""),
                "kda_precise": p.get("kda", ""),
                "kills_per_min": p.get("kills_per_min", ""),
                # Aghanims
                "aghs_scepter": 1 if p.get("aghanims_scepter") else 0,
                "aghs_shard": 1 if p.get("aghanims_shard") else 0,
                # Benchmarks (percentile vs all players on that hero)
                "bench_gpm_pct": _bench(p, "gold_per_min"),
                "bench_xpm_pct": _bench(p, "xp_per_min"),
                "bench_kills_pct": _bench(p, "kills_per_min"),
                "bench_lh_pct": _bench(p, "last_hits_per_min"),
                "bench_hero_dmg_pct": _bench(p, "hero_damage_per_min"),
                "bench_tower_dmg_pct": _bench(p, "tower_damage"),
                "bench_healing_pct": _bench(p, "hero_healing_per_min"),
            }
    return None


def _bench(player, key):
    """Extract benchmark percentile for a given stat."""
    benchmarks = player.get("benchmarks", {})
    entry = benchmarks.get(key, {})
    pct = entry.get("pct")
    if pct is not None:
        return f"{pct:.3f}"
    return ""


def main():
    os.makedirs(CACHE_DIR, exist_ok=True)

    id_to_item, id_to_hero = load_constants()
    print(f"Loaded {len(id_to_item)} items, {len(id_to_hero)} heroes")

    match_ids, player_matches = get_all_match_ids()
    print(f"\nFound {len(match_ids)} unique matches to fetch")

    # Check cache hits
    cached = sum(1 for mid in match_ids
                 if os.path.exists(os.path.join(CACHE_DIR, f"{mid}.json")))
    to_fetch = len(match_ids) - cached
    print(f"Cached: {cached}, Need to fetch: {to_fetch}")
    if to_fetch > 0:
        est = to_fetch * RATE_LIMIT_DELAY
        print(f"Estimated time: {est:.0f}s ({est/60:.1f} min)\n")

    # Fetch all matches
    match_cache = {}
    for i, mid in enumerate(match_ids):
        match_data = fetch_match(mid)
        if match_data:
            match_cache[mid] = match_data
        else:
            print(f"  FAILED to fetch match {mid}")

        # Rate limit only for non-cached fetches
        cache_path = os.path.join(CACHE_DIR, f"{mid}.json")
        if not os.path.exists(cache_path) or match_data is None:
            time.sleep(RATE_LIMIT_DELAY)

        if (i + 1) % 10 == 0:
            print(f"  Progress: {i+1}/{len(match_ids)}")

    print(f"\nFetched {len(match_cache)} matches successfully")

    # New columns to add
    new_cols = [
        "item_0", "item_1", "item_2", "item_3", "item_4", "item_5",
        "backpack_0", "backpack_1", "backpack_2", "neutral_item",
        "gpm", "xpm", "net_worth", "total_gold", "gold_spent", "level",
        "hero_damage", "tower_damage", "hero_healing", "last_hits", "denies",
        "obs_placed", "sen_placed", "camps_stacked", "stuns",
        "lane", "lane_role",
        "actions_per_min", "kda_precise", "kills_per_min",
        "aghs_scepter", "aghs_shard",
        "bench_gpm_pct", "bench_xpm_pct", "bench_kills_pct",
        "bench_lh_pct", "bench_hero_dmg_pct", "bench_tower_dmg_pct",
        "bench_healing_pct",
    ]

    # Write enriched CSVs for each player
    for pid in PLAYER_IDS:
        src_path = os.path.join(PROJECT_DIR, f"{pid}.csv")
        out_path = os.path.join(PROJECT_DIR, f"{pid}_detailed.csv")

        with open(src_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            orig_cols = reader.fieldnames
            rows = list(reader)

        all_cols = orig_cols + new_cols
        enriched = 0

        with open(out_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=all_cols)
            writer.writeheader()

            for row in rows:
                mid = row["match_id"]
                if mid in match_cache:
                    extra = extract_player_data(
                        match_cache[mid], pid, id_to_item, id_to_hero)
                    if extra:
                        row.update(extra)
                        enriched += 1
                    else:
                        for col in new_cols:
                            row.setdefault(col, "")
                else:
                    for col in new_cols:
                        row.setdefault(col, "")

                writer.writerow(row)

        print(f"  {pid}: {enriched}/{len(rows)} matches enriched -> {out_path}")

    print("\nDone! Enriched CSVs written as *_detailed.csv")


if __name__ == "__main__":
    main()
