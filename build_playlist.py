import requests

OUTPUT_FILE = "playlist.m3u"

# 1. Your Live TV M3U links
LIVE_TV_URLS = [
    "PASTE_YOUR_EXISTING_M3U_LINK_HERE",
    "https://github.io",
    "https://github.io",
]

def fetch_archive_vod(query, group_name, limit=30):
    """Fetches legal public-domain MP4 movies/shows from Internet Archive."""
    entries = []
    search_url = (
        f"https://archive.org{query}+AND+mediatype:movies+AND+format:MPEG4"
        f"&fl[]=identifier,title&rows={limit}&page=1&output=json"
    )
    try:
        items = requests.get(search_url, timeout=15).json()["response"]["docs"]
        for item in items:
            ident = item["identifier"]
            title = item.get("title", ident).replace(",", " ")
            # Find the direct .mp4 file inside the item's metadata
            meta = requests.get(f"https://archive.org{ident}", timeout=15).json()
            for f in meta.get("files", []):
                if f.get("name", "").endswith(".mp4"):
                    mp4_url = f"https://archive.org{ident}/{f['name']}"
                    poster = f"https://archive.org{ident}"
                    entries.append(f'#EXTINF:-1 tvg-logo="{poster}" group-title="{group_name}",{title}\n{mp4_url}\n')
                    break
    except Exception as e:
        print(f"Error fetching {group_name}: {e}")
    return entries

def main():
    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        out.write("#EXTM3U\n")

        # Add Live TV feeds
        for url in LIVE_TV_URLS:
            if url.startswith("http"):
                try:
                    lines = requests.get(url, timeout=15).text.splitlines()
                    for line in lines:
                        if line.strip() and not line.startswith("#EXTM3U"):
                            out.write(line + "\n")
                except Exception as e:
                    print(f"Failed to load {url}: {e}")

        # Auto-fetch Public Domain Movies & Classic Series (Populates VOD tabs)
        movies = fetch_archive_vod("feature_films", "Movies - Classic Cinema", limit=40)
        series = fetch_archive_vod("classic_tv", "Series - Classic TV", limit=30)

        out.writelines(movies)
        out.writelines(series)

if __name__ == "__main__":
    main()
