import json 
import random

with open('questions.json', 'r') as f:
    questions = json.load(f)

print(random.choice(questions))