import os
import uuid
import json
import pandas as pd
from flask import Blueprint, jsonify, request
from app.config import DOCUMENTS_DIR

bp = Blueprint("datasets", __name__)
DATASETS_DIR = os.path.join(DOCUMENTS_DIR, "datasets")
os.makedirs(DATASETS_DIR, exist_ok=True)

# In-memory registry (in a real app, use MongoDB, but this matches the previous approach)
_datasets = {}

def _load_registry():
    global _datasets
    reg_path = os.path.join(DATASETS_DIR, "registry.json")
    if os.path.exists(reg_path):
        with open(reg_path, 'r', encoding='utf-8') as f:
            _datasets = json.load(f)

def _save_registry():
    reg_path = os.path.join(DATASETS_DIR, "registry.json")
    with open(reg_path, 'w', encoding='utf-8') as f:
        json.dump(_datasets, f)

_load_registry()

@bp.route('/api/datasets', methods=['GET'])
def api_list_datasets():
    datasets = []
    for ds_id, ds in _datasets.items():
        datasets.append({
            "id": ds_id,
            "name": ds.get("name", "Unknown"),
            "filename": ds.get("filename", ""),
            "count": ds.get("count", 0)
        })
    return jsonify({"datasets": datasets})

@bp.route('/api/datasets/upload', methods=['POST'])
def api_upload_dataset():
    if 'file' not in request.files:
        return jsonify({'error': 'Nessun file caricato'}), 400

    file = request.files['file']
    name = request.form.get('name', file.filename)

    ds_id = str(uuid.uuid4())[:8]
    ext = file.filename.split('.')[-1].lower()

    filepath = os.path.join(DATASETS_DIR, f"{ds_id}.{ext}")
    file.save(filepath)

    try:
        if ext == 'csv':
            df = pd.read_csv(filepath)
        elif ext == 'json':
            df = pd.read_json(filepath)
        else:
            os.remove(filepath)
            return jsonify({'error': 'Formato non supportato'}), 400

        count = len(df)
        _datasets[ds_id] = {
            "name": name,
            "filename": file.filename,
            "path": filepath,
            "ext": ext,
            "count": count
        }
        _save_registry()

        return jsonify({'success': True, 'id': ds_id})
    except Exception as e:
        if os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': str(e)}), 500

@bp.route('/api/datasets/<ds_id>/query', methods=['GET'])
def api_query_dataset(ds_id):
    if ds_id not in _datasets:
        return jsonify({"error": "Dataset non trovato"}), 404

    ds = _datasets[ds_id]
    page = int(request.args.get('page', 1))
    query = request.args.get('q', '').lower()
    size = 50

    try:
        if ds['ext'] == 'csv':
            df = pd.read_csv(ds['path'])
        else:
            df = pd.read_json(ds['path'])

        if query:
            # Simple text search across all string columns
            mask = df.astype(str).apply(lambda x: x.str.contains(query, case=False, na=False)).any(axis=1)
            df = df[mask]

        total = len(df)
        start = (page - 1) * size
        end = start + size

        results = df.iloc[start:end].fillna("").to_dict(orient='records')

        return jsonify({
            "name": ds['name'],
            "total": total,
            "results": results
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
