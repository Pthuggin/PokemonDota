import csv
import os
import requests
import sys
from datetime import datetime, timezone

STEAM64_OFFSET = 76561197960265728
OPENDOTA_API = "https://api.opendota.com/api"

GAME_MODE_TURBO = 23


def steam_id_to_account_id(steam_id):
    """Convert a Steam64 ID to a Steam32 account ID. Passes through if already 32-bit."""
    steam_id = int(steam_id)
    if steam_id > STEAM64_OFFSET:
        return steam_id - STEAM64_OFFSET
    return steam_id


def refresh_player(account_id):
    """Request OpenDota to refresh the player's match data."""
    requests.post(f"{OPENDOTA_API}/players/{account_id}/refresh")


def get_hero_map():
    """Fetch all heroes and return a dict of hero_id -> localized_name."""
    resp = requests.get(f"{OPENDOTA_API}/heroes")
    resp.raise_for_status()
    return {hero["id"]: hero["localized_name"] for hero in resp.json()}


def get_turbo_matches(account_id, limit=200):
    """Fetch up to `limit` turbo matches for the given account ID."""
    # Parsed match history
    url = f"{OPENDOTA_API}/players/{account_id}/matches"
    params = {
        "game_mode": GAME_MODE_TURBO,
        "limit": limit,
    }
    resp = requests.get(url, params=params)
    resp.raise_for_status()
    matches = resp.json()

    # Also check recentMatches for any not yet indexed
    seen_ids = {m["match_id"] for m in matches}
    resp = requests.get(f"{OPENDOTA_API}/players/{account_id}/recentMatches")
    resp.raise_for_status()
    for match in resp.json():
        if match.get("game_mode") == GAME_MODE_TURBO and match["match_id"] not in seen_ids:
            matches.append(match)

    # Sort newest first and cap at limit
    matches.sort(key=lambda m: m["start_time"], reverse=True)
    return matches[:limit]


def format_duration(seconds):
    """Format match duration as mm:ss."""
    return f"{seconds // 60}:{seconds % 60:02d}"


def export_to_csv(matches, account_id, hero_map):
    """Export matches to a CSV file named after the account ID."""
    filename = f"{account_id}.csv"
    filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)

    headers = [
        "match_id", "date_utc", "hero", "team", "result", "duration",
        "kills", "deaths", "assists", "game_mode", "lobby_type",
        "average_rank", "party_size", "leaver_status", "hero_variant",
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)

        for match in matches:
            player_slot = match["player_slot"]
            radiant = player_slot < 128
            team = "Radiant" if radiant else "Dire"
            won = match["radiant_win"] == radiant
            hero_name = hero_map.get(match["hero_id"], f"Unknown ({match['hero_id']})")
            match_time = datetime.fromtimestamp(match["start_time"], tz=timezone.utc)

            writer.writerow([
                match["match_id"],
                match_time.strftime("%Y-%m-%d %H:%M:%S"),
                hero_name,
                team,
                "Won" if won else "Lost",
                format_duration(match["duration"]),
                match.get("kills", 0),
                match.get("deaths", 0),
                match.get("assists", 0),
                match.get("game_mode"),
                match.get("lobby_type"),
                match.get("average_rank", ""),
                match.get("party_size", ""),
                match.get("leaver_status", ""),
                match.get("hero_variant", ""),
            ])

    return filepath


def main():
    if len(sys.argv) < 2:
        print("Usage: python Dota.py <player_id>")
        print("  player_id can be a Steam64 ID, Steam32 ID, or OpenDota player ID")
        sys.exit(1)

    steam_id = sys.argv[1]
    account_id = steam_id_to_account_id(steam_id)

    print(f"Refreshing player data for account {account_id}...")
    refresh_player(account_id)

    print("Fetching hero data...")
    hero_map = get_hero_map()

    print("Fetching last 200 turbo matches...")
    matches = get_turbo_matches(account_id, limit=200)

    if not matches:
        print("No turbo matches found for this player.")
        sys.exit(0)

    filepath = export_to_csv(matches, account_id, hero_map)
    print(f"Exported {len(matches)} turbo matches to {filepath}")


if __name__ == "__main__":
    main()
