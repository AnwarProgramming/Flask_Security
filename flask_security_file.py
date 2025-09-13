from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

# pip install flask_security_too -command to install flask_security
from flask_security import UserMixin, RoleMixin, Security, SQLAlchemyUserDatastore

app = Flask(__name__)

db = SQLAlchemy()
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database_name.db'
app.config['SECURITY_PASSWORD_SALT'] = 'my_precious_two'
app.config['SECRET_KEY'] = 'my_precious'

db.init_app(app)


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    active = db.Column(db.Boolean(), default=True)

    # Required fields for Flask-Security
    fs_uniquifier = db.Column(db.String(255), unique=True, nullable=False)
    fs_token_uniquifier = db.Column(db.String(255), unique=True, nullable=False)

    roles  = db.relationship('Role', secondary='user_roles', backref=db.backref('users', lazy='dynamic'))

    def __repr__(self):
        return f'<User {self.username}>'

class Role(db.Model, RoleMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))

    def __repr__(self):
        return f'<Role {self.name}>'

class UserRoles(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'), nullable=False)

    def __repr__(self):
        return f'<UserRoles user_id={self.user_id} role_id={self.role_id}>'

user_datastore = SQLAlchemyUserDatastore(db, User, Role)
security = Security(app, user_datastore)


with app.app_context():
    db.create_all()

    user_role = user_datastore.find_or_create_role(name='user', description='User Role')
    admin_role = user_datastore.find_or_create_role(name='admin', description='Admin Role')
    manager_role = user_datastore.find_or_create_role(name='manager', description='Manager Role')
    
    if user_datastore.find_user(username='super_user') is None:
        user_datastore.create_user(
            username='super_user',
            email='superuser@gmail.com',
            password='superuser',

            roles = [user_role, admin_role, manager_role]
        )
    if user_datastore.find_user(username='manager') is None:
        user_datastore.create_user(
            username='manager',
            email='manager@gmail.com',
            password='manager',
            
        roles = [manager_role]
    )

    print(Role.query.all())
    print(User.query.all())
    print(UserRoles.query.all())
    db.session.commit()



@app.route('/', methods=['GET'])
def home():
    return "<h1>Welcome to the Flask App</h1>"

if __name__ == '__main__':
    app.run(debug=True)