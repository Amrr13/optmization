import os
import zipfile
import threading
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import database
from ga import run_evolution

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
EXTRACT_FOLDER = 'data'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(EXTRACT_FOLDER, exist_ok=True)

# Initialize database
database.init_db()

@app.route('/api/dataset', methods=['POST'])
def upload_dataset():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    if file and file.filename.endswith('.zip'):
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Extract
        extract_path = os.path.join(EXTRACT_FOLDER, filename.replace('.zip', ''))
        os.makedirs(extract_path, exist_ok=True)
        with zipfile.ZipFile(filepath, 'r') as zip_ref:
            zip_ref.extractall(extract_path)
            
        return jsonify({'message': 'Dataset uploaded and extracted successfully', 'path': extract_path})
    return jsonify({'error': 'Invalid file type. Please upload a ZIP file.'}), 400

@app.route('/api/evolve/start', methods=['POST'])
def start_evolution():
    data = request.json
    dataset_path = data.get('dataset_path')
    if not dataset_path or not os.path.exists(dataset_path):
        return jsonify({'error': 'Invalid dataset path'}), 400
        
    generations = data.get('generations', 5)
    pop_size = data.get('pop_size', 6)
    
    run_id = database.create_run(dataset_path)
    
    # Start evolution in background thread
    thread = threading.Thread(target=run_evolution, args=(run_id, dataset_path, generations, pop_size))
    thread.start()
    
    return jsonify({'message': 'Evolution started', 'run_id': run_id})

@app.route('/api/evolve/progress', methods=['GET'])
def get_progress():
    run_id = request.args.get('run_id', type=int)
    progress = database.get_latest_run_progress(run_id)
    if not progress:
        return jsonify({'message': 'No runs found'})
    return jsonify(progress)

@app.route('/api/evolve/best', methods=['GET'])
def get_best_models():
    limit = request.args.get('limit', default=5, type=int)
    models = database.get_best_models(limit)
    return jsonify(models)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
