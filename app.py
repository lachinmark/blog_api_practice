from blog_db_adapter import AdapterDB, db
from flask import Flask, request, jsonify, redirect, url_for
from flask_migrate import Migrate
from flask_login import current_user, login_user, login_required, logout_user, LoginManager

from utils import is_relevant_user

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# stores data in the session, without it flask_login does not work
app.secret_key = "secret"

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login_view"

db.init_app(app)
migrate = Migrate(app, db)
adapter = AdapterDB()

@login_manager.user_loader
def load_user(user_id):
    return adapter.get_user(user_id)

@app.route("/register", methods=["GET", "POST"])
def register_view():
    if request.method == "GET":
        return '''
                    <form method="post" style="text-align:center; margin-top:50px;">
                        <h2>Registration page</h2>
                        <input type="text" name="username" placeholder="Username">

                        <input type="password" name="password" placeholder="Password">

                        <label for="role">Role:</label>
                        <select name="role" id="role">
                            <option value="admin">admin</option>
                            <option value="editor">editor</option>
                            <option value="user" selected>user</option>
                        </select><br><br>

                        <input type="submit" value="Sign Up">
                    </form>
                '''

    else:
        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]
        user = adapter.create_user(name=username, password=password, role=role)

        if user:
            login_user(user)
            return redirect(url_for("create_list_posts_api_view"))

@app.route("/login", methods=["GET", "POST"])
def login_view():
    if request.method == "GET":
        return '''
            <form method="post" style="text-align:center; margin-top:50px;">
                <h2>Login page</h2>
                <input type="text" name="username" placeholder="Username">
                <input type="password" name="password" placeholder="Password">
                <input type="submit" value="Login">
            </form>
        '''
    else:
        username = request.form["username"]
        password = request.form["password"]

        user = adapter.get_user_by_name(username)

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("create_list_posts_api_view"))

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return {"msg": "Logged out!"}


@app.route("/users", methods=["GET", "POST"])
def create_list_users_api_view():
    if request.method == "POST":
        data = request.get_json()
        name = data.get("name")
        if name is None:
            return jsonify({"error": "Name is required"}), 400
        user = adapter.create_user(name)
        return jsonify(user.as_dict()), 201
    else:
        users = adapter.list_users()
        return jsonify([user.as_dict() for user in users]), 200


@app.route("/users/<int:user_id>", methods=["GET", "DELETE", "PATCH"])
@login_required
def get_delete_api_view(user_id):
    if request.method == "GET":
        user = adapter.get_user(user_id)
        if user is None:
            return jsonify({"error": "User not found"}), 404
        return jsonify(user.as_dict()), 200

    elif request.method == "PATCH":
        if is_relevant_user(user_id, current_user.get_id()):
            data = request.get_json()
            name = data.get("name")
            role = data.get("role")
            if name is None and role is None:
                return jsonify({"error": "Missing required fields: 'name' or 'role'"})
            user = adapter.update_user(user_id, name=name, role=role)
            if user is None:
                return jsonify({"status": "User is not found"})
            else:
                return jsonify({"status": "user updated"})
        else:
            return jsonify({"error": "Permission not allowed"}), 403

    else:
        if is_relevant_user(user_id, current_user.get_id()):
            if adapter.delete_user(user_id):
                return jsonify({"status": "Success"}), 200
            else:
                return jsonify({"error": "User not found"}), 404
        else:
            return jsonify({"error": "Permission not allowed"}), 403



@app.route("/posts", methods=["GET", "POST"])
@login_required
def create_list_posts_api_view():
    if request.method == "POST":
        data = request.get_json()
        title = data.get("title")
        if None in (title, current_user.get_id()):
            return jsonify({"error": "Missing required field", "title": title, "user_id": current_user.get_id()}), 400
        post = adapter.create_post(post=title, user_id=current_user.get_id())
        return jsonify(post.as_dict()), 201
    else:
        posts = adapter.list_posts()
        return jsonify([post.as_dict() for post in posts]), 200


@app.route("/posts/<int:post_id>", methods=["GET", "DELETE", "PATCH"])
def get_delete_posts_api_view(post_id):
    post = adapter.get_post(post_id)
    if post is None:
        return jsonify({"error": "Post not found"}), 404

    if request.method == "GET":
        return jsonify(post.as_dict()), 200

    elif request.method == "PATCH":
        if is_relevant_user(post.user_id, current_user.get_id()):
            data = request.get_json()
            title = data.get("title")
            if title is None:
                return jsonify({"error": "Missing required field: 'title'"})
            adapter.update_post(post_id, title=title)
            return jsonify({"status": "post updated"})
        else:
            return jsonify({"error": "Permission not allowed"}), 403

    else:
        if is_relevant_user(post.user_id, current_user.get_id()) and adapter.delete_post(post_id):
            return jsonify({"status": "Success"}), 200
        else:
            return jsonify({"error": "Post not found"}), 404



with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')