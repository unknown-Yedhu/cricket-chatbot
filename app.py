from flask import Flask, render_template, request
import requests

app = Flask(__name__)

# RapidAPI Credentials
RAPID_API_KEY = "d4fc2018d3msh8bc4b7d984061dbp130534jsn66da54b603d8"
RAPID_API_HOST = "cricbuzz-cricket.p.rapidapi.com"


@app.route("/", methods=["GET", "POST"])
def home():
    reply = ""

    if request.method == "POST":
        user_input = request.form["message"].lower()

        headers = {
            "X-RapidAPI-Key": RAPID_API_KEY,
            "X-RapidAPI-Host": RAPID_API_HOST
        }

        found_match = None

        try:
            # -----------------------------------
            # PLAYER STATS
            # -----------------------------------

            if "rohit sharma" in user_input:
                reply = """
🏏 Player: Rohit Sharma

Matches: 250+
Runs: 10,500+
Strike Rate: 90+
Centuries: 31
Role: Opening Batsman
"""

            elif "virat kohli" in user_input:
                reply = """
🏏 Player: Virat Kohli

Matches: 275+
Runs: 13,000+
Strike Rate: 93+
Centuries: 47
Role: Top Order Batsman
"""

            elif "ms dhoni" in user_input:
                reply = """
🏏 Player: MS Dhoni

Matches: 350+
Runs: 10,000+
Role: Wicket Keeper + Finisher
"""

            # -----------------------------------
            # TEAM DETAILS
            # -----------------------------------

            elif "rcb" in user_input:
                reply = """
🏏 Team: Royal Challengers Bengaluru (RCB)

Captain: Faf du Plessis
Home Ground: M. Chinnaswamy Stadium
Star Player: Virat Kohli
"""

            elif "csk" in user_input:
                reply = """
🏏 Team: Chennai Super Kings (CSK)

Captain: MS Dhoni
Home Ground: Chepauk Stadium
Star Player: Ravindra Jadeja
"""

            elif "mumbai indians" in user_input or user_input == "mi":
                reply = """
🏏 Team: Mumbai Indians (MI)

Captain: Hardik Pandya
Home Ground: Wankhede Stadium
Star Player: Rohit Sharma
"""

            # -----------------------------------
            # LIVE SCORE + INTERNATIONAL MATCHES
            # -----------------------------------

            elif "live score" in user_input or "international" in user_input:
                live_url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"

                response = requests.get(live_url, headers=headers)
                data = response.json()

                for match_type in data.get("typeMatches", []):
                    if (
                        "international" in user_input
                        and match_type.get("matchType", "").lower() != "international"
                    ):
                        continue

                    for series_match in match_type.get("seriesMatches", []):
                        wrapper = series_match.get("seriesAdWrapper", {})
                        matches = wrapper.get("matches", [])

                        if matches:
                            found_match = matches[0]
                            break

                    if found_match:
                        break

            # -----------------------------------
            # IPL UPCOMING MATCHES
            # -----------------------------------

            elif "ipl" in user_input:
                upcoming_url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/upcoming"

                response = requests.get(upcoming_url, headers=headers)
                data = response.json()

                for match_type in data.get("typeMatches", []):
                    if match_type.get("matchType", "").lower() == "league":

                        for series_match in match_type.get("seriesMatches", []):
                            wrapper = series_match.get("seriesAdWrapper", {})
                            series_name = str(
                                wrapper.get("seriesName", "")
                            ).lower()

                            if (
                                "indian premier league" in series_name
                                or "ipl" in series_name
                            ):
                                matches = wrapper.get("matches", [])

                                if matches:
                                    found_match = matches[0]
                                    break

                    if found_match:
                        break

            # -----------------------------------
            # GENERAL MATCH DETAILS
            # -----------------------------------

            elif "match details" in user_input or "today match" in user_input:
                live_url = "https://cricbuzz-cricket.p.rapidapi.com/matches/v1/live"

                response = requests.get(live_url, headers=headers)
                data = response.json()

                for match_type in data.get("typeMatches", []):
                    for series_match in match_type.get("seriesMatches", []):
                        wrapper = series_match.get("seriesAdWrapper", {})
                        matches = wrapper.get("matches", [])

                        if matches:
                            found_match = matches[0]
                            break

                    if found_match:
                        break

            # -----------------------------------
            # DEFAULT HELP MESSAGE
            # -----------------------------------

            else:
                reply = """
I can help with:

🏏 Today IPL Match
🌍 International Matches
📊 Live Score
👤 Player Stats
🏆 Team Details
📍 Match Venue
📅 Match Schedule

Try asking:

• Today IPL match
• Live score
• International match today
• Virat Kohli stats
• RCB team details
"""

            # -----------------------------------
            # FINAL OUTPUT WITH LIVE SCORE
            # -----------------------------------

            if found_match:
                match_info = found_match.get("matchInfo", {})
                match_score = found_match.get("matchScore", {})

                team1 = match_info.get("team1", {}).get("teamName", "Team 1")
                team2 = match_info.get("team2", {}).get("teamName", "Team 2")
                series = match_info.get("seriesName", "N/A")
                status = match_info.get("status", "Upcoming")
                venue = match_info.get("venueInfo", {}).get("ground", "N/A")

                team1_score = "N/A"
                team2_score = "N/A"

                if "team1Score" in match_score:
                    inngs1 = match_score["team1Score"].get("inngs1", {})
                    runs = inngs1.get("runs", 0)
                    wickets = inngs1.get("wickets", 0)
                    overs = inngs1.get("overs", 0)
                    team1_score = f"{runs}/{wickets} ({overs} overs)"

                if "team2Score" in match_score:
                    inngs2 = match_score["team2Score"].get("inngs1", {})
                    runs = inngs2.get("runs", 0)
                    wickets = inngs2.get("wickets", 0)
                    overs = inngs2.get("overs", 0)
                    team2_score = f"{runs}/{wickets} ({overs} overs)"

                reply = f"""
🏏 Match: {team1} vs {team2}

📍 Series: {series}

📊 Score:
{team1}: {team1_score}
{team2}: {team2_score}

📌 Status: {status}

🏟 Venue: {venue}
"""

            elif reply == "":
                reply = "Sorry, no matching cricket data found."

        except Exception as e:
            reply = f"Error: {str(e)}"

    return render_template("index.html", reply=reply)


if __name__ == "__main__":
    app.run(debug=True)