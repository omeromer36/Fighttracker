from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///fighttracker.db"

db = SQLAlchemy(app)


class Training(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sport = db.Column(db.String(100), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "sport": self.sport
        }


@app.route("/api/trainings", methods=["GET"])
def get_trainings():
    trainings = db.session.scalars(db.select(Training)).all()

    return jsonify([t.to_dict() for t in trainings])


@app.route("/api/trainings", methods=["POST"])
def add_training():
    data = request.get_json()

    if not isinstance(data, dict) or not data.get("sport"):
        return jsonify({"error": "Sportart fehlt"}), 400

    training = Training(sport=data["sport"])

    db.session.add(training)
    db.session.commit()

    return jsonify(training.to_dict()), 201


@app.route("/api/trainings/<int:id>", methods=["DELETE"])
def delete_training(id):
    training = db.get_or_404(Training, id)

    db.session.delete(training)
    db.session.commit()

    return jsonify({"message": "Training gelöscht"}), 200


@app.route("/api/trainings/<int:id>", methods=["PUT"])
def update_training(id):
    training = db.get_or_404(Training, id)
    data = request.get_json()

    if not isinstance(data, dict) or not data.get("sport"):
        return jsonify({"error": "Sportart fehlt"}), 400

    training.sport = data["sport"]
    db.session.commit()

    return jsonify(training.to_dict()), 200


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)