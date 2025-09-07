# immich-sync-albums
This script will sync all albums from one [immich](https://github.com/immich-app/immich) server to another.

I recently wanted to consolidate all my photos into an [immich](https://github.com/immich-app/immich) instance. Since I imported photos manually over time, not all the metadata was correct, missing dates, etc. I was able to move all the photos into a new instance, but all the work I did to create hundreds of albums was lost.

This simple Python script will recreate and populate all albums in SERVER 1 and replicate them on SERVER 2 using the photo checksum values to write to the replicated albums.



# ✅ Requirements
Python 3.x

- requests package (`pip install requests`)
- tqdm package (`pip install tqdm`)
- dotenv package (`pip install dotenv`)

Immich tokens for both servers (username/password or API key)

Admin access to both Immich servers


# 🧠 Assumptions
Assets (photos/videos) have been transferred and maintain filename/checksum consistency.

You have admin/user access to both servers.

> [!IMPORTANT]
UPDATED FOR NEW IMMICH API PERMISSIONS - API key must have permission to:

* Read albums
* Read assets
* Create albums
* Add assets to albums


# 🎞️ Usage:

1. Download or clone this repository
2. Copy `.env.example` to `.env`
3. Enter your server details in `.env`
4. Run the script

TLDR

```bash
git clone repo_url
cd immich-sync-albums
cp .env.example .env
vim .env
python albums.py
```
