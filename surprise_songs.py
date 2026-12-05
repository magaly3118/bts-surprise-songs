import json
import requests
from datetime import datetime

# request info
API_KEY = ""
BTS_MBID = "0d79fe8e-ba27-4859-bb8c-2f255f346853"  # BTS MusicBrainz ID

URL = f"https://api.setlist.fm/rest/1.0/artist/{BTS_MBID}/setlists"

headers = {
    "x-api-key": API_KEY,
    "Accept": "application/json"
}

page = 1
stop = False

surprise_songs = {}
song_count = {}

while not stop or page < 6:
    params = {"p": page}
    print(f"Fetching page {page} of setlists for BTS...")

    # fetch data from setlist.fm API
    response = requests.get(URL, headers=headers, params=params)

    if response.status_code == 200:
        print("Successfully fetched data from setlist.fm")

        data = response.json()
        setlists = data.get("setlist", []) # 

        for setlist in setlists:
            # only consider setlists from the "ARIRANG" tour
            tour_name = setlist.get("tour", {}).get("name")
            if tour_name != "ARIRANG":
                continue

            # extract concert date and location
            concert_date = setlist.get("eventDate")
            concert_place = setlist.get("venue", {}).get("city")
            concert_city = concert_place.get("name") 
            concert_country = concert_place.get("country")


            # check if the setlist has sets
            subsets = setlist.get("sets", {}).get("set", [])
            if not subsets:
                print(f"Missing set for concert on {concert_date} in {concert_city}, {concert_country}")
                continue
            
            surprise_songs_concert_i = []
            for subset in subsets:
                # ignore subsets that aren't the encore 
                if "encore" not in subset:
                    continue

                # extract songs from the encore subset
                for songs in subset.get("song", []):
                    song_name = songs.get("name", "")

                    if song_name.lower() in ["come over", "butter", "dynamite", "please", "into the sun", "ment", "one more night"]:
                        continue

                    surprise_songs_concert_i.append(song_name)

                    if song_name in song_count:
                        song_count[song_name] += 1
                    else:
                        song_count[song_name] = 1

            surprise_songs[concert_date] = surprise_songs_concert_i

            # first tour stop was on 09-04-2026, concerts fetched newest first
            if concert_date == "09-04-2026":
                stop = True
        
        page += 1
    
    # catch errors
    else:
        print(f"Failed to fetch data page {page}: {response.status_code}, {response.text}")



# write dict to json file and save, order by date (date format: str(DD-MM-YYYY)
surprise_songs = dict(sorted(surprise_songs.items(), key=lambda item: datetime.strptime(item[0], "%d-%m-%Y")))
with open("surprise_songs.json", "w") as f:
    json.dump(surprise_songs, f, indent=4)  

# save song count to a separate json file, order by frequency
song_count = dict(sorted(song_count.items(), key=lambda item: item[1], reverse=True))
with open("song_count.json", "w") as f:
    json.dump(song_count, f, indent=4)

print(f"Concerts saved: {len(surprise_songs)}")

            
