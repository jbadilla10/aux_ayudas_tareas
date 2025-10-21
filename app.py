from flask import Flask, request, render_template, redirect, url_for, session, jsonify
from flask_cors import cross_origin
from utils.validations import validate_login_user, validate_register_user, validate_confession, validate_conf_img
from database import db
from werkzeug.utils import secure_filename
import hashlib, filetype, os, random, uuid
from datetime import datetime, timedelta
import time

UPLOAD_FOLDER = 'static/uploads'

app = Flask(__name__)
app.secret_key = "secret_key"
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1000 * 1000

# --- Auth routes ---

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("contrasenna")
        email = request.form.get("email")
        error = ""
        if validate_register_user(username, password, email):
            # try to register user
            status, msg = db.register_user(username, password, email)
            if status:
                # set user field in session
                session["user"] = username
                return redirect(url_for("index"))
            error += msg
        else:
            error += "Uno de los campos no es valido."

        return render_template("auth/register.html", error=error)
    
    elif request.method == "GET":
        if session.get("user", None):
            return redirect(url_for("index"))
        else:
            return render_template("auth/register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("contrasenna")
        error = ""
        if validate_login_user(username, password):
            # try to login
            status, msg = db.login_user(username, password)
            if status:
                # set user field in session
                session["user"] = username
                return redirect(url_for("index"))
            error += msg
        else:
            error += "Uno de los campos no es valido."

        return render_template("auth/login.html", error=error)
    
    elif request.method == "GET":
        if session.get("user", None):
            return redirect(url_for("index"))
        else:
            return render_template("auth/login.html")


@app.route("/logout", methods=["GET"])
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


# --- User routes ---

@app.route("/profile/<int:id>", methods=["GET"])
@app.route("/profile", methods=["GET"])
def profile(id=None):
    if not id:
        user = session.get("user", None)
        if not user:
            return redirect(url_for("login"))
        user = db.get_user_by_username(user)
    else:
        user = db.get_user_by_id(id)
    if user.profile_image: # no es None
        profile_picture = url_for('static', filename=f"uploads/{user.profile_image}")
    else:
        profile_picture = url_for('static', filename="svg/anonymous.svg")
    
    return render_template("confessions/profile.html", username=user.username, email=user.email, profile_picture=profile_picture)

@app.route("/profile/edit", methods=["POST"])
def edit_img():
    user = session.get("user", None)
    if not user:
        return redirect(url_for("login"))
    
    new_img = request.files.get("profile-img")


    if validate_conf_img(new_img):
        _filename_hash = hashlib.sha256(
            secure_filename(new_img.filename).encode("utf-8")
            ).hexdigest()
        

        _extension = filetype.guess(new_img).extension

        img_filename = f"{_filename_hash}_{str(uuid.uuid4())}.{_extension}" 

        # remove from file system the previous image
        old_img = db.get_profile_picture(user)
        if old_img:
            os.remove(os.path.join(app.config["UPLOAD_FOLDER"], old_img))

        # save new image and update user profile picture in db
        new_img.save(os.path.join(app.config["UPLOAD_FOLDER"], img_filename))
        db.change_profile_picture(user, img_filename)

    return redirect(url_for('profile'))

# --- Confession routes ---

@app.route("/", methods=["GET"])
def index():
    user = session.get("user", None)
    if not user:
        return redirect(url_for("login"))
    
    # --- get user profile picture for the nav bar ---
    
    user_profile_picture = db.get_profile_picture(user)
    if user_profile_picture:
        profile_picture = url_for('static', filename=f"uploads/{user_profile_picture}")
    else:
        profile_picture = url_for('static', filename="svg/anonymous.svg")
    
    # get last confessions
    PAGE_SIZE = 3
    data = []
    likes = db.get_likes()
    for conf in db.get_confessions(page_size=PAGE_SIZE):
        user = db.get_user_by_id(conf.user_id)

        conf_author_img = f"uploads/{user.profile_image}" if user.profile_image else "svg/anonymous.svg"
        conf_img = f"uploads/{conf.conf_img}" if conf.conf_img else "svg/anonymous.svg"

        data.append({
            "id": conf.id,
            "author": user.username,
            "author_img": url_for('static', filename=conf_author_img),
            "title": conf.conf_title,
            "content": conf.conf_text,
            "path_image": url_for('static', filename=conf_img),
            "user_id":conf.user_id,
            "likes": likes.get(conf.id, 0),
            "conf_timestamp": conf.timestamp,
        })
    
    return render_template("confessions/confesiones.html", data=data, profile_picture=profile_picture)


@app.route("/post-conf", methods=["POST"])
def post_conf():
    username = session.get("user", None)
    if username is None:
        return redirect(url_for("login"))

    conf_title = request.form.get("conf-title")
    conf_text = request.form.get("conf-text")
    conf_img = request.files.get("conf-img")

    if validate_confession(conf_text, conf_img):
        # 1. generate random name for img
        _filename = hashlib.sha256(
            secure_filename(conf_img.filename).encode("utf-8")
            ).hexdigest()
        _extension = filetype.guess(conf_img).extension
        img_filename = f"{_filename}_{str(uuid.uuid4())}.{_extension}"

        # 2. save img as a file
        conf_img.save(os.path.join(app.config["UPLOAD_FOLDER"], img_filename))

        # 3. save confession in db
        user = db.get_user_by_username(username)
        db.create_confession(conf_title, conf_text, img_filename, user.id, datetime.now())

    return redirect(url_for("index"))

@app.route("/get-conf/<string:title_substring>", methods=["GET"])
@app.route("/get-conf/", methods=["GET"])
def get_conf(title_substring=None):
    user = session.get("user", None)
    if not user:
        return jsonify({"status": "error", "data": []}), 400
    
    if not title_substring:
        return jsonify({"status": "ok", "data": []})
    
    all_conf = db.get_confessions()
    match_conf = [c.conf_title for c in all_conf if title_substring.lower() in c.conf_title.lower()]
    return jsonify({"status": "ok", "data": match_conf})

@app.route("/like", methods=["POST"])
@cross_origin(origin="127.0.0.1", supports_credentials=True)
def like():
    user = session.get("user")
    if not user:
        return jsonify({"status": "error", "data": "User not logged in"}), 400

    real_user = db.get_user_by_username(user)

    data = request.get_json()

    conf_id = data['conf_id']
    db.like_conf(real_user.id, conf_id)
    
    return jsonify({"status": "ok"})


# --- Stats ---


@app.route("/stats", methods=["GET"])
def stats():
    return render_template("confessions/stats.html")

@app.route("/get-stats-data", methods=["GET"])
@cross_origin(origin="127.0.0.1", supports_credentials=True)
def get_stats_data():
    """
    Since we don't have that many confessions yet but we NEED to show off
    our fancy new chart, we are going to generate some random data.
    """
    get_random_date = lambda start_date, end_date : start_date + timedelta(seconds=random.randint(0, int((end_date - start_date).total_seconds())))
    get_random_int = lambda start_int, end_int: random.randint(start_int, end_int)
    
    random_data = [{
        "date": get_random_date(datetime(2023, 1, 1), datetime(2025, 12, 31)),
        "count": get_random_int(1, 10)
    } for _ in range(50)]
    random_data.sort(key=lambda x: x["date"])

    for row in random_data:
        row["date"] = row["date"].strftime("%Y-%m-%d")
    time.sleep(5)
    return jsonify(random_data)

if __name__ == "__main__":
    app.run(debug=True)
