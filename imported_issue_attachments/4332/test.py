# coding=utf8
import base64
from sqlalchemy.ext.hybrid import hybrid_property
import flask
from flask_sqlalchemy import SQLAlchemy

app = flask.Flask('Hybrid property Test')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
db = SQLAlchemy(app)

########################################

class User(db.Model):
    pk = db.Column(db.Integer, primary_key=True)
    _password = db.Column(db.String(255), nullable=False)

    @hybrid_property
    def password(self):
        return self._password

    @password.setter
    def _set_password(self, plaintext):
        self._password = base64.urlsafe_b64encode(plaintext.encode('utf-8'))  # encryption for demo only

########################################

db.drop_all()
db.create_all()


########################################

user = User(password='test')
print(user)
