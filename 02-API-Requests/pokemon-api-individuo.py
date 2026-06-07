# This script is an example of how to make requests to an API
# We will define three functions: Extraction, Transforming and Loading.

import requests # Library to make REST requests to a data source (API)
import json # Library that helps us parse response from data sources (JSON responses)
from datetime import datetime

def extract_pokemon_data(pokemon_name):
    url = f"https://pokeapi.co/api/v2/pokemon/{pokemon_name}"
    response = requests.get(url)

    if response.status_code == 200:
        return response.json()
    else:
        return None

def transform_pokemon_data(pokemon_data):
    parsed_data = {
        'name': pokemon_data['name'],
        'moves_list_comprehension': [move['move']['name'] for move in pokemon_data['moves']],
        'held_items_list_comprehension': [item['item']['name'] for item in pokemon_data['held_items']],
        'held_items_count': len(pokemon_data['held_items']),
        'timestamp': datetime.now().strftime("%B %d, %Y at %I:%M %p")
    }
    return parsed_data

def load_pokemon_data(pokemon_data):
    with open('./pokemon_data2.json', 'w') as file:
        json.dump(pokemon_data, file, indent=4)

pokemon = 'amoonguss'
data = extract_pokemon_data(pokemon)
clean_data = transform_pokemon_data(data)

print("Loading data into pokemon_data2.json...")
load_pokemon_data(clean_data)
print("Successfully loaded!")