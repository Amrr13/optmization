import sqlite3
import json
conn = sqlite3.connect('backend/automl.db')
c = conn.cursor()
c.execute("SELECT genes FROM models WHERE model_path='models_saved/run_4_gen_5_ind_0.pt'")
res = c.fetchone()
if res:
    print(res[0])
else:
    print("Not found")
