from flask import Flask, render_template

app = Flask(__name__)

videos = [
    {
        "id": 1,
        "title": "Python for Beginners",
        "channel": "Code Master",
        "views": 1200,
        "likes": 0,
        "dislikes": 0,
        "liked": False
    },
    {
        "id": 2,
        "title": "World Cup Final Round",
        "channel": "Football TV",
        "views": 5400,
        "likes": 0,
        "dislikes": 0,
        "liked": False
    },
    {
        "id": 3,
        "title": "Full Gameplay Tekken 8",
        "channel": "Gaming World",
        "views": 8900,
        "likes": 0,
        "dislikes": 0,
        "liked": False
    },
    {
        "id": 4,
        "title": "Learn Flask in 30 Minutes",
        "channel": "Tech Academy",
        "views": 1500,
        "likes": 0,
        "dislikes": 0,
        "liked": False
    },
    {
        "id": 5,
        "title": "How to Build a Website with HTML & CSS",
        "channel": "Web Dev",
        "views": 3200,
        "likes": 0,
        "dislikes": 0,
        "liked": False
    }
]


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/videos")
def video_list():
    return render_template("videos.html", videos=videos)


@app.route("/videos/<int:video_id>")
def video_detail(video_id):
    for video in videos:
        if video["id"] == video_id:
            video["views"] += 1
            return render_template("video_detail.html", video=video)

    return "Video not found", 404


@app.route("/like/<int:video_id>")
def like_video(video_id):
    for video in videos:
        if video["id"] == video_id:

            if not video["liked"]:
                video["likes"] += 1
                video["liked"] = True

            return render_template("video_detail.html", video=video)

    return "Video not found", 404


@app.route("/dislike/<int:video_id>")
def dislike_video(video_id):
    for video in videos:
        if video["id"] == video_id:
            video["dislikes"] += 1
            return render_template("video_detail.html", video=video)

    return "Video not found", 404


if __name__ == "__main__":
    app.run(debug=True)