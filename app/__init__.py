from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from config import Config

db           = SQLAlchemy()
login_manager = LoginManager()
mail         = Mail()              # ← add this

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)             # ← add this
    login_manager.login_view = 'auth.login'

    from app.routes.auth    import auth
    from app.routes.shop    import shop
    from app.routes.cart    import cart
    from app.routes.orders  import orders
    from app.routes.support import support
    from app.routes.admin   import admin

    app.register_blueprint(auth)
    app.register_blueprint(shop)
    app.register_blueprint(cart)
    app.register_blueprint(orders)
    app.register_blueprint(support)
    app.register_blueprint(admin)

    return app