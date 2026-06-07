# This script is an example of how to make requests to an API
# We will define three functions: Extraction, Transforming and Loading.

import requests # Library to make REST requests to a data source (API)
import json # Library that helps us parse response from data sources (JSON responses)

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
        'moves_keys': list(pokemon_data['moves'][0].keys()),
        'move_1': pokemon_data['moves'][0]['move']['name'],
        'move_2': pokemon_data['moves'][1]['move']['name'],
        'moves_list_comprehension': [move['move']['name'] for move in pokemon_data['moves']],
        'moves_count': len(pokemon_data['moves'])
    }
    return parsed_data

def load_pokemon_data(pokemon_data):
    with open('./pokemon_data.json', 'w') as file:
        json.dump(pokemon_data, file, indent=4)

data = extract_pokemon_data("charmander")
clean_data = transform_pokemon_data(data)

print("Loading data into pokemon_data.json...")
load_pokemon_data(clean_data)
print("Successfully loaded!")