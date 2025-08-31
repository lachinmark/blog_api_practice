from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_intro.flask_habits.FLASK_server import app


db = SQLAlchemy()

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    posts = db.relationship("Post", back_populates='user', cascade="all, delete-orphan")

    def as_dict(self):
        return {"id": self.id, "name": self.name}

class Post(db.Model):
    __tablename__ = "posts"
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user = db.relationship('User', back_populates='posts')

    def as_dict(self):
        return {"status": "posted", "date": self.date.isoformat()}


class AdapterDB:
    def create_user(self, name):
        user = User(name=name)
        db.session.add(user)
        db.session.commit()
        return user

    def list_users(self):
        return User.query.all()

    def get_user(self, user_id):
        user = User.query.get(user_id)
        if not user:
            return None
        return user

    def track_user(self, user_id):
        user = User.query.get(user_id)
        if not user:
            return None

        track = Post(user=user)
        db.session.add(track)
        db.session.commit()
        return track

    def delete_user(self, user_id):
        user = User.query.get(user_id)
        if user:
            db.session.delete(user)
            db.session.commit()
            return True
        return False


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        adapter = AdapterDB()
        adapter.create_user("Bodega")
        print(adapter.list_users())