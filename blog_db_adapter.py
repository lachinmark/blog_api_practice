from typing import Optional

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
#from blog_api_practice.app import app
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash


db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    password_hash = db.Column(db.String, nullable=False, server_default="123")
    posts = db.relationship("Post", back_populates='user', cascade="all, delete-orphan")
    role = db.Column(db.String, nullable=False, server_default="user")

    def as_dict(self):
        return {"id": self.id, "name": self.name, "posts": [post.as_dict() for post in self.posts], "role": self.role}

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def has_permission(self, perm):
        role_perm = {
            "admin": ["view", "edit", "delete"],
            "editor": ["view", "edit"],
            "user": ["view"]
        }
        return perm in role_perm.get(self.role, [])


class Post(db.Model):
    __tablename__ = "posts"
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, default=datetime.utcnow)
    title = db.Column(db.String)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user = db.relationship('User', back_populates='posts')

    def as_dict(self):
        return {"date": self.date.isoformat(), "post_id": self.id,  "title": self.title, "user_name": self.user.name}


class AdapterDB:
    def create_user(self, name, role, password):
        user = User(name=name, role=role)
        user.set_password(password)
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

    def get_user_by_name(self, username):
        return User.query.filter_by(name=username).first_or_404()

    def delete_user(self, user_id):
        user = User.query.get(user_id)
        if user:
            db.session.delete(user)
            db.session.commit()
            return True
        return False

    def update_user(self, user_id, name=None, role=None):
        user = User.query.get(user_id)
        if user:
            if name is not None:
                user.name = name
            if role is not None:
                user.role = role
            db.session.commit()
            return user
        return # returns None


    def create_post(self, post, user_id):
        post = Post(title=post, user_id=user_id)
        db.session.add(post)
        db.session.commit()
        return post

    def list_posts(self):
        return Post.query.all()

    def get_post(self, post_id) -> Optional[Post, None]:
        post = User.query.get(post_id)
        if not post:
            return None
        return post

    def delete_post(self, post_id):
        post = User.query.get(post_id)
        if post:
            db.session.delete(post)
            db.session.commit()
            return True
        return False

    def update_post(self, post_id, title):
        post = User.query.get(post_id)
        if post:
            post.title = title
            db.session.commit()
            return post
        return


# if __name__ == '__main__':
#     with app.app_context():
#         db.create_all()
#
#         adapter = AdapterDB()
#         adapter.create_user("Bodega")
#         print(adapter.list_users())