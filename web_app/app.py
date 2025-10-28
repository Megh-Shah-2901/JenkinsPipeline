from flask import Flask, request, render_template
import pickle
import numpy as np
import waitress
import requests

app = Flask(__name__)

with open('./model.pkl', 'rb') as f:
    model = pickle.load(f)
    

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST', 'GET'])
def predict():
    if request.method=='POST':
        sepal_length = float(request.form['sepal_length'])
        sepal_width = float(request.form['sepal_width'])
        petal_length = float(request.form['petal_length'])
        petal_width = float(request.form['petal_width'])

        # Create a DataFrame with the same column names as used during training
        features = np.array([[sepal_length, sepal_width, petal_length, petal_width]])
        print(features.shape)
        prediction = model.predict(features)
        make_entry = requests.post('http://db:8001/add_record', json={
            "sepal_length": sepal_length,
            "sepal_width": sepal_width,
            "petal_length": petal_length,
            "petal_width": petal_width,
            "predicted_class": int(prediction[0])
        })
        print(f"Entry made: {make_entry}")
        return render_template('index.html', prediction_text=f'Predicted class: {prediction[0]}')
    
    return render_template('index.html', prediction_text='')

@app.route('/predictions', methods=['GET'])
def predictions():
    all_predictions = requests.get('http://db:8001/view_records').json()
    print(f"All predictions: {all_predictions['records']}")
    return render_template('index.html', predictions=all_predictions['records'])

if __name__ == '__main__':
    waitress.serve(app, host='0.0.0.0', port=8002)
