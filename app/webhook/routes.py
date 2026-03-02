"""
Webhook Receiver Blueprint
Handles incoming GitHub webhook events and serves as the API backend for the dashboard.
"""
from flask import Blueprint, request, jsonify, render_template
from app.extensions import mongo
from datetime import datetime
import pytz

webhook = Blueprint('Webhook', __name__)

@webhook.route('/webhook/receiver', methods=["POST"])
def receiver():
    """
    Endpoint to receive GitHub Webhook events.
    Supports: PUSH, PULL_REQUEST (opened, reopened, synchronize), and MERGE.
    """
    if request.headers.get('Content-Type') != 'application/json':
        return jsonify({"error": "Unsupported Media Type"}), 415

    payload = request.json
    event_type = request.headers.get('X-GitHub-Event')

    if not event_type:
        return jsonify({"error": "Missing X-GitHub-Event header"}), 400

    def get_ordinal(n):
        return str(n) + ("th" if 11 <= n % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))

    now = datetime.now(pytz.utc)
    day_with_suffix = get_ordinal(now.day)
    data = {
        "request_id": None,
        "author": None,
        "action": None,
        "from_branch": None,
        "to_branch": None,
        "timestamp": f"{day_with_suffix} {now.strftime('%B %Y - %I:%M %p UTC')}"
    }

    # ----- Event Processing Logic -----

    if event_type == 'push':
        data["request_id"] = payload.get('after')
        data["author"] = payload.get('sender', {}).get('login')
        data["action"] = "PUSH"
        data["to_branch"] = payload.get('ref', '').split('/')[-1]
        # PUSH doesn't have a from_branch in this context
        
    elif event_type == 'pull_request':
        pr = payload.get('pull_request', {})
        action = payload.get('action')
        
        data["request_id"] = str(pr.get('id'))
        data["author"] = pr.get('user', {}).get('login')
        data["from_branch"] = pr.get('head', {}).get('ref')
        data["to_branch"] = pr.get('base', {}).get('ref')
        
        if action == 'closed' and pr.get('merged') == True:
            # SPECIAL: Brownie Points - Detecting a Merge action specifically
            data["action"] = "MERGE"
        elif action == 'opened' or action == 'reopened' or action == 'synchronize':
            data["action"] = "PULL_REQUEST"
        else:
            return jsonify({"message": f"PR action {action} ignored"}), 200

    if data["action"]:
        mongo.db.actions.insert_one(data)
        return jsonify({"message": "Data stored successfully"}), 201

    return jsonify({"message": "Event ignored"}), 200

@webhook.route('/webhook/api/actions', methods=["GET"])
def get_actions():
    actions = list(mongo.db.actions.find().sort("_id", -1).limit(10))
    for action in actions:
        action['_id'] = str(action['_id'])
    return jsonify(actions)

@webhook.route('/')
def index():
    return render_template('index.html')
