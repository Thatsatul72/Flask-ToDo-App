from flask import Flask, render_template
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from models import db
from auth import auth_bp
from api import api_bp

def create_app():
    app = Flask(__name__, template_folder='templates')
    app.config.from_object(Config)

    db.init_app(app)
    JWTManager(app)
    CORS(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)

    @app.get('/')
    def index():
        return render_template('index.html')

    @app.cli.command('init-db')
    def init_db():
        with app.app_context():
            db.create_all()
            print('Initialized the database.')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
