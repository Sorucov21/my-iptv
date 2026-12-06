import requests

OUTPUT_FILE = "playlist.m3u"

# Assembled cleanly so nothing gets truncated
BASE_IPTV = "https://" + "iptv-org.github.io" + "/iptv"

LIVE_TV_URLS = [
    # 1. Paste your own existing M3U link inside the quotes below (if you have one):
    "",
    # 2. Azerbaijan & Turkey Live TV:
    BASE_IPTV + "/countries/az.m3u",
    BASE_IPTV + "/countries/tr.m3u",
]

def fetch_archive_vod(query, group_name, limit=30):
    """Fetches legal public-domain MP4 movies/shows from Internet Archive."""
    entries = []
    search_url = (
        "https://archive.org" + query + "+AND+mediatype:movies+AND+format:MPEG4"
        "&fl[]=identifier,title&rows=" + str(limit) + "&page=1&output=json"
    )
    try:
        items = requests.get(search_url, timeout=15).json()["response"]["docs"]
        for item in items:
            ident = item["identifier"]
            title = item.get("title", ident).replace(",", " ")
            meta = requests.get("https://archive.org" + ident, timeout=15).json()
            for f in meta.get("files", []):
                if f.get("name", "").endswith(".mp4"):
                    mp4_url = "https://archive.org" + ident + "/" + f["name"]
                    poster = "https://archive.org" + ident
                    entries.append(f'#EXTINF:-1 tvg-logo="{poster}" group-title="{group_name}",{title}\n{mp4_url}\n')
                    break
    except Exception as e:
        print(f"Error fetching {group_name}: {e}")
    return entries

def main():
    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        out.write("#EXTM3U\n")

        # 1. Add Live TV feeds (skipping any accidental HTML pages)
        for url in LIVE_TV_URLS:
            if url.startswith("http"):
                try:
                    text = requests.get(url, timeout=15).text
                    if "<!DOCTYPE html>" in text or "<html" in text:
                        print(f"Skipping HTML page at {url}")
                        continue
                    for line in text.splitlines():
                        if line.strip() and not line.startswith("#EXTM3U"):
                            out.write(line + "\n")
                except Exception as e:
                    print(f"Failed to load {url}: {e}")

        # 2. Auto-fetch Azerbaijani & Classic Movies (Direct .mp4 VOD links)
        azeri_movies = fetch_archive_vod("(azerbaijan OR azerbaijani OR azerbaycan)", "Movies - Azərbaycan", limit=30)
        classic_movies = fetch_archive_vod("feature_films", "Movies - Classic Cinema", limit=30)

        out.writelines(azeri_movies)
        out.writelines(classic_movies)

if __name__ == "__main__":
    main()
