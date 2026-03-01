from flask import Flask, render_template, request, redirect, url_for
import requests

app = Flask(__name__)

# 🔥 Your TMDB API Key
API_KEY = "79ba508668989f8da4394a2f5f53a11c"

# 🚀 MEMORY CACHE
movie_cache = {}
trending_cache = []

# ⭐ Temporary storage
user_review_storage = {}
community_movies_storage = []


# =====================================
# USER RECOMMENDATIONS (1–50)
# =====================================
user_recommendations = {
    1: ["Inception", "Interstellar", "The Dark Knight"],
    2: ["Titanic", "Avatar", "The Terminator"],
    3: ["The Avengers", "Iron Man", "Thor"],
    4: ["Joker", "The Batman", "Man of Steel"],
    5: ["Frozen", "Moana", "Coco"],
    6: ["John Wick", "Mission Impossible", "Gladiator"],
    7: ["Harry Potter", "The Lord of the Rings", "The Hobbit"],
    8: ["Spider-Man", "Deadpool", "Doctor Strange"],
    9: ["Transformers", "Pacific Rim", "Godzilla"],
    10: ["Fast & Furious", "Need for Speed", "Rush"],
    11: ["The Conjuring", "Hereditary", "A Quiet Place"],
    12: ["The Godfather", "Pulp Fiction", "Goodfellas"],
    13: ["Toy Story", "Finding Nemo", "Up"],
    14: ["Blade Runner 2049", "Dune", "Arrival"],
    15: ["The Hangover", "Superbad", "Step Brothers"],
    16: ["The Shawshank Redemption", "Forrest Gump", "Seven"],
    17: ["Parasite", "Squid Game", "Train to Busan"],
    18: ["Sherlock Holmes", "Knives Out", "Shutter Island"],
    19: ["The Lion King", "Aladdin", "Beauty and the Beast"],
    20: ["Top Gun: Maverick", "Mad Max: Fury Road", "Logan"],
    21: ["Get Out", "Us", "Nope"],
    22: ["Everything Everywhere All At Once", "The Whale", "Minari"],
    23: ["Ratatouille", "WALL-E", "Inside Out"],
    24: ["Die Hard", "Lethal Weapon", "Predator"],
    25: ["Scream", "Halloween", "Friday the 13th"],
    26: ["The Matrix", "Speed", "Point Break"],
    27: ["Shrek", "Kung Fu Panda", "How to Train Your Dragon"],
    28: ["Zodiac", "Prisoners", "Gone Girl"],
    29: ["La La Land", "The Greatest Showman", "Whiplash"],
    30: ["The Green Mile", "Schindler's List", "The Pianist"],
    31: ["Alien", "Aliens", "Prometheus"],
    32: ["Indiana Jones", "Jurassic Park", "Jaws"],
    33: ["Fight Club", "The Social Network", "Gone Girl"],
    34: ["The Wolf of Wall Street", "The Departed", "The Irishman"],
    35: ["Baby Driver", "Scott Pilgrim vs. the World", "Hot Fuzz"],
    36: ["No Country for Old Men", "Fargo", "The Big Lebowski"],
    37: ["Django Unchained", "Inglourious Basterds", "Kill Bill"],
    38: ["Star Wars", "The Empire Strikes Back", "Return of the Jedi"],
    39: ["Black Panther", "Ant-Man", "Guardians of the Galaxy"],
    40: ["The Notebook", "About Time", "A Walk to Remember"],
    41: ["Kingsman", "The Gentlemen", "Snatch"],
    42: ["Sicario", "Hell or High Water", "Wind River"],
    43: ["Sing 2", "Despicable Me", "Minions"],
    44: ["Midsommar", "The Witch", "The Lighthouse"],
    45: ["300", "Troy", "Kingdom of Heaven"],
    46: ["1917", "Dunkirk", "Saving Private Ryan"],
    47: ["The Shining", "A Clockwork Orange", "2001: A Space Odyssey"],
    48: ["Grand Budapest Hotel", "Moonrise Kingdom", "Isle of Dogs"],
    49: ["Drive", "The Nice Guys", "Nightcrawler"],
    50: ["American Psycho", "The Prestige", "The Machinist"]
}


# =====================================
# GET TRENDING MOVIES
# =====================================
def get_trending_movies():
    global trending_cache

    if trending_cache:
        return trending_cache

    try:
        url = f"https://api.themoviedb.org/3/movie/popular?api_key={API_KEY}"
        response = requests.get(url, timeout=5)
        data = response.json()

        trending = []
        for movie in data.get("results", [])[:12]:
            trending.append({
                "id": movie.get("id"),
                "title": movie.get("title"),
                "poster": f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}",
                "rating": round(movie.get("vote_average", 0), 1)
            })

        trending_cache = trending
        return trending

    except:
        return []


# =====================================
# SEARCH MOVIE
# =====================================
def get_movie_details(movie_name):

    if movie_name in movie_cache:
        return movie_cache[movie_name]

    try:
        url = "https://api.themoviedb.org/3/search/movie"
        params = {"api_key": API_KEY, "query": movie_name}

        response = requests.get(url, params=params, timeout=5)
        data = response.json()

        if data.get("results"):
            movie = data["results"][0]

            details = {
                "id": movie.get("id"),
                "title": movie.get("title"),
                "poster": f"https://image.tmdb.org/t/p/w500{movie.get('poster_path')}",
                "rating": round(movie.get("vote_average", 0), 1)
            }

            movie_cache[movie_name] = details
            return details

    except:
        return None


# =====================================
# MOVIE EXTRAS
# =====================================
def get_movie_extras(movie_id):
    try:
        v_url = f"https://api.themoviedb.org/3/movie/{movie_id}/videos?api_key={API_KEY}"
        r_url = f"https://api.themoviedb.org/3/movie/{movie_id}/reviews?api_key={API_KEY}"

        videos = requests.get(v_url, timeout=5).json().get("results", [])
        tmdb_reviews = requests.get(r_url, timeout=5).json().get("results", [])

        trailer = next(
            (v["key"] for v in videos if v["site"] == "YouTube" and v["type"] == "Trailer"),
            None
        )

        return trailer, tmdb_reviews

    except:
        return None, []


# =====================================
# HOME ROUTE
# =====================================
@app.route("/", methods=["GET", "POST"])
def home():

    recommendations = []
    error_message = ""
    section_title = "Trending Now"

    if request.method == "POST":

        user_id = request.form.get("user_id")
        search_query = request.form.get("search_query")

        if user_id:
            try:
                user_id = int(user_id)

                if user_id in user_recommendations:
                    section_title = f"Recommended for User {user_id}"

                    for movie in user_recommendations[user_id]:
                        details = get_movie_details(movie)
                        if details:
                            recommendations.append(details)
                else:
                    error_message = "User ID not found (1-50)."

            except ValueError:
                error_message = "Enter valid User ID."

        elif search_query:
            details = get_movie_details(search_query)

            if details:
                recommendations.append(details)
                section_title = "Search Results"
            else:
                error_message = "Movie not found."

    else:
        recommendations = get_trending_movies()

    return render_template(
        "index.html",
        recommendations=recommendations,
        community_movies=community_movies_storage,
        error_message=error_message,
        section_title=section_title
    )


# =====================================
# ADD MOVIE ROUTE
# =====================================
@app.route("/add_movie", methods=["POST"])
def add_movie():

    new_movie_title = request.form.get("new_movie_title")

    if new_movie_title:
        details = get_movie_details(new_movie_title)

        if details and details not in community_movies_storage:
            community_movies_storage.insert(0, details)

    return redirect(url_for("home"))


# =====================================
# MOVIE DETAIL PAGE
# =====================================
@app.route("/movie/<int:movie_id>", methods=["GET", "POST"])
def movie_detail(movie_id):

    m_url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"
    movie_data = requests.get(m_url, timeout=5).json()

    trailer, tmdb_reviews = get_movie_extras(movie_id)

    if movie_id not in user_review_storage:
        user_review_storage[movie_id] = []

    if request.method == "POST":
        new_review = {
            "author": request.form.get("name"),
            "content": request.form.get("comment"),
            "user_rating": request.form.get("rating")
        }

        user_review_storage[movie_id].insert(0, new_review)

    all_reviews = user_review_storage[movie_id] + tmdb_reviews

    return render_template(
        "details.html",
        movie=movie_data,
        reviews=all_reviews,
        trailer=trailer
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)