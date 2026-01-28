import flask
import json
from pathlib import Path
from flask import Flask, request, render_template, jsonify

# Application paths
BASE_DIR = Path(__file__).parent

# Create Flask app and point to the templates folder explicitly
app = Flask(__name__, template_folder=str(BASE_DIR / 'templates'))

# Global members data
members = []

def load_members():
    """Load members from JSON file into global members list"""
    global members
    books_path = BASE_DIR / 'books.json'
    if not books_path.exists():
        members = []
        return

    with books_path.open('r', encoding='utf-8') as f:
        raw_members = json.load(f)

    members = []
    for record in raw_members:
        try:
            member_id = int(record.get('memberid', 0))
        except (TypeError, ValueError):
            member_id = 0

        members.append({
            "member_id": member_id,
            "name": record.get('name', '') or '',
            "height_cm": record.get('height', ''),
            "weight_kg": record.get('weight', ''),
        })


# Initialize members data on startup
load_members()

# ---------------- Root Route ----------------
@app.route("/")
def index():
    return render_template('index.html')

# ---------------- Members Route ----------------
@app.route("/api/members")
def get_members():
    return jsonify(members)

@app.route("/api/members/<int:id>")
def get_member_by_id(id):
    for member in members:
        if member['member_id'] == id:
            return jsonify(member)
    return jsonify({"error": "Member not found"}), 404

@app.route("/api/members/save", methods=['POST'])
def save_member():
    new_member = request.get_json(silent=True)
    if not new_member:
        return jsonify({"error": "Invalid JSON body"}), 400

    try:
        new_member_id = int(new_member.get('member_id', 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid member_id"}), 400

    new_member['member_id'] = new_member_id

    # Update existing member if found
    for i, member in enumerate(members):
        if member['member_id'] == new_member['member_id']:
            members[i] = new_member
            return jsonify({"message": "Member updated successfully"}), 200

    # Otherwise add as a new member
    members.append(new_member)
    return jsonify({"message": "Member created"}), 201

@app.route("/api/members/search", methods=['POST'])
def search_members():
    criteria = request.get_json()
    name = criteria.get('name', '').lower()

    filtered_members = [
        member for member in members
        if (name in member['name'].lower() if name else True)
    ]

    return jsonify(filtered_members)

if __name__ == "__main__":
    # Development server — use `flask run` or a production server for deployment
    app.run(debug=True, host="0.0.0.0", port=5500)
