import requests
from tqdm import tqdm
from dotenv import load_dotenv
import os

# === HELPERS ===
def get_headers(api_key):
    return {
        "x-api-key": api_key,
        "Accept": "application/json"
    }

def get_albums(server_url, headers):
    r = requests.get(f"{server_url}/albums", headers=headers)
    r.raise_for_status()
    return r.json()

def get_album_assets(server_url, headers, album_id):
    r = requests.get(f"{server_url}/albums/{album_id}", headers=headers)
    r.raise_for_status()
    return r.json()

def check_bulk_upload(server_url, headers, assets):
    r = requests.post(f"{server_url}/assets/bulk-upload-check", headers=headers, json={"assets": assets})
    r.raise_for_status()
    return r.json()

def get_assets(server_url, headers):
    r = requests.get(f"{server_url}/assets", headers=headers)
    r.raise_for_status()
    return r.json()

def create_album(server_url, headers, album_name):
    r = requests.post(f"{server_url}/albums", headers=headers, json={"albumName": album_name})
    r.raise_for_status()
    return r.json()["id"]

def add_to_album(server_url, headers, album_id, asset_ids):
    if not asset_ids:
        return
    r = requests.put(f"{server_url}/albums/{album_id}/assets", headers=headers, json={"ids": asset_ids})
    r.raise_for_status()

# === MAIN ===
def main():
    # Load config from environment
    load_dotenv()
    missing_vars = []
    for var in ["SERVER1_URL", "SERVER2_URL", "API_KEY_1", "API_KEY_2"]:
        if not os.getenv(var):
            missing_vars.append(var)
    if missing_vars:
        print(f"❌ Missing configuration: {', '.join(missing_vars)}")
        print("Please ensure all variables are set and try again.")
        return

    SERVER1_URL = os.getenv("SERVER1_URL")
    SERVER2_URL = os.getenv("SERVER2_URL")
    API_KEY_1 = os.getenv("API_KEY_1")
    API_KEY_2 = os.getenv("API_KEY_2")

    headers1 = get_headers(API_KEY_1)
    headers2 = get_headers(API_KEY_2)

    print("Fetching albums and assets...")
    try:
        # Get albums and their assets
        albums1 = get_albums(SERVER1_URL, headers1)
        album_definitions = []

        # Map assets between servers by checksum
        for album in tqdm(albums1):
            album_assets = get_album_assets(SERVER1_URL, headers1, album["id"])
            assets_info = [
                {"id": asset["id"], "checksum": asset["checksum"]}
                for asset in album_assets["assets"]
            ]

            matched_asset_ids = []
            response = check_bulk_upload(SERVER2_URL, headers2, assets_info)
            for result in response.get("results", []):
                if result.get("action") == "reject" and "assetId" in result:
                    matched_asset_ids.append(result["assetId"])

            album_definitions.append({
                "id": album["id"],
                "albumName": album["albumName"],
                "assets": assets_info,
                "mapped_asset_ids": matched_asset_ids
            })

        # Get existing albums on server 2
        albums2 = get_albums(SERVER2_URL, headers2)
        albums2_lookup = {album["albumName"]: album for album in albums2}

    except Exception as e:
        print(f"❌ Failed to fetch data: {e}")
        return

    print(f"Recreating or updating {len(album_definitions)} albums on Server 2...")

    for album in tqdm(album_definitions, desc="Albums"):
        album_name = album.get("albumName", "Unnamed Album")
        mapped_asset_ids = album.get("mapped_asset_ids", [])
        if not mapped_asset_ids:
            print(f"⚠️  Skipping album '{album_name}' — no matching assets found.")
            continue

        try:
            # Add or update album with matched assets
            existing_album = albums2_lookup.get(album_name)
            if existing_album:
                album_id = existing_album["id"]
            else:
                album_id = create_album(SERVER2_URL, headers2, album_name)
            add_to_album(SERVER2_URL, headers2, album_id, mapped_asset_ids)

        except Exception as e:
            print(f"❌ Failed to process album '{album_name}': {e}")
            continue

    print("✅ Album recreation completed.")

if __name__ == "__main__":
    main()
