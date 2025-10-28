from flask import Flask, request, render_template
import waitress
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
base_dir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(base_dir, 'predictions.db')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

_orig_class_create_all = SQLAlchemy.create_all


db = SQLAlchemy(app)
class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sepal_length = db.Column(db.Float)
    sepal_width = db.Column(db.Float, nullable=False)
    petal_length = db.Column(db.Float, nullable=False)
    petal_width = db.Column(db.Float, nullable=False)
    predicted_class = db.Column(db.Integer, nullable=False)

@app.route("/add_record", methods=["POST"])
def add_record():
    data = request.get_json()
    sepal_length = data.get("sepal_length")
    sepal_width = data.get("sepal_width")
    petal_length = data.get("petal_length")
    petal_width = data.get("petal_width")
    predicted_class = data.get("predicted_class")
    new_record = Prediction(sepal_length=sepal_length, sepal_width=sepal_width,
                            petal_length=petal_length, petal_width=petal_width,
                            predicted_class=int(predicted_class))
    db.session.add(new_record)
    db.session.commit()
    return {"message": "Record added successfully"}, 201

@app.route('/view_records', methods=['GET'])
def view_records():
    records = Prediction.query.all()
    records_list = [
        {
            "id": r.id,
            "sepal_length": r.sepal_length,
            "sepal_width": r.sepal_width,
            "petal_length": r.petal_length,
            "petal_width": r.petal_width,
            "predicted_class": r.predicted_class
        }
        for r in records
    ]
    return {"records": records_list}, 200


@app.route('/health', methods=['GET'])
def health():
    """Simple health endpoint used by container healthcheck."""
    return {"status": "ok"}, 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    waitress.serve(app, host='0.0.0.0', port=8001)
