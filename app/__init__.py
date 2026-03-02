from flask import Flask
from app.webhook.routes import webhook
from app.extensions import mongo

def create_app():
    app = Flask(__name__)
    
    # Configure MongoDB
    app.config["MONGO_URI"] = "mongodb+srv://shreyashgaikwad27_db_user:XTNnhSQIfv8Rl7Vx@cluster0.kb3yekr.mongodb.net/github_webhooks?retryWrites=true&w=majority&appName=Cluster0"
    
    # Initialize extensions
    mongo.init_app(app)

    # Register blueprints
    app.register_blueprint(webhook)

    return app
