from blog_api_practice.blog_db_adapter import AdapterDB, db
from flask import Flask, request, jsonify

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
adapter = AdapterDB()

@app.route("/users", methods=["GET", "POST"])
def create_list_api_view():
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



@app.route("/users/<int:user_id>/track", methods=["POST"])
def track_user_api_view(user_id):
    track = adapter.track_user(user_id)
    if track is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify(track.as_dict()), 200


@app.route("/users/<int:user_id>", methods=["GET", "DELETE"])
def get_delete_api_view(user_id):
    if request.method == "GET":
        user = adapter.get_user(user_id)
        if user is None:
            return jsonify({"error": "User not found"}), 404
        return jsonify(user.as_dict()), 200
    else:
        if adapter.delete_user(user_id):
            return jsonify({"status": "Success"}), 200
        else:
            return jsonify({"error": "User not found"}), 404



with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)