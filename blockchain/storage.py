import json
import os
from blockchain.block import create_genesis

def save_data(filename, data):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

def load_data(filename):
    if not os.path.exists(filename):
        data = {"blocks": [create_genesis("My first blockchain")], "waiting": []}
        save_data(filename, data)
    with open(filename, "r", encoding="utf-8") as file:
        return json.load(file)