import sqlite3
import json
import os

DB_PATH = "automl.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            status TEXT,
            dataset_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS generations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id INTEGER,
            gen_number INTEGER,
            best_fitness REAL,
            avg_fitness REAL,
            FOREIGN KEY(run_id) REFERENCES runs(id)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS models (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            gen_id INTEGER,
            genes TEXT,
            fitness REAL,
            model_path TEXT,
            FOREIGN KEY(gen_id) REFERENCES generations(id)
        )
    ''')
    conn.commit()
    conn.close()

def create_run(dataset_path):
    conn = get_db()
    c = conn.cursor()
    c.execute('INSERT INTO runs (status, dataset_path) VALUES (?, ?)', ('running', dataset_path))
    run_id = c.lastrowid
    conn.commit()
    conn.close()
    return run_id

def update_run_status(run_id, status):
    conn = get_db()
    c = conn.cursor()
    c.execute('UPDATE runs SET status = ? WHERE id = ?', (status, run_id))
    conn.commit()
    conn.close()

def save_generation(run_id, gen_number, best_fitness, avg_fitness, models):
    conn = get_db()
    c = conn.cursor()
    c.execute('INSERT INTO generations (run_id, gen_number, best_fitness, avg_fitness) VALUES (?, ?, ?, ?)',
              (run_id, gen_number, best_fitness, avg_fitness))
    gen_id = c.lastrowid
    
    for m in models:
        c.execute('INSERT INTO models (gen_id, genes, fitness, model_path) VALUES (?, ?, ?, ?)',
                  (gen_id, json.dumps(m['genes']), m['fitness'], m.get('model_path', '')))
    
    conn.commit()
    conn.close()

def get_latest_run_progress(run_id=None):
    conn = get_db()
    c = conn.cursor()
    if run_id is None:
        c.execute('SELECT id, status FROM runs ORDER BY id DESC LIMIT 1')
        row = c.fetchone()
        if not row:
            return None
        run_id = row['id']
        status = row['status']
    else:
        c.execute('SELECT status FROM runs WHERE id = ?', (run_id,))
        status = c.fetchone()['status']

    c.execute('SELECT gen_number, best_fitness, avg_fitness FROM generations WHERE run_id = ? ORDER BY gen_number ASC', (run_id,))
    gens = [dict(r) for r in c.fetchall()]
    conn.close()
    return {'run_id': run_id, 'status': status, 'generations': gens}

def get_best_models(limit=5):
    conn = get_db()
    c = conn.cursor()
    c.execute('''
        SELECT m.id, m.genes, m.fitness, g.gen_number 
        FROM models m 
        JOIN generations g ON m.gen_id = g.id 
        ORDER BY m.fitness DESC LIMIT ?
    ''', (limit,))
    models = [dict(r) for r in c.fetchall()]
    conn.close()
    return models
