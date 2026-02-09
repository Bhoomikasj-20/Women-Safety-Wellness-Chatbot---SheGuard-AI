import sys
import os

# Mocking Flask for test
sys.path.append(os.getcwd())
from app import OFFLINE_INTENTS, calculate_intent_score, get_intent_and_actions

test_phrases = [
    "I feel sad",
    "I'm scared",
    "Help me relax",
    "I want motivation",
    "I feel unsafe",
    "Someone is watching me",
    "Hi there",
    "Can you help me?"
    "I feel so happy"
]

print(f"{'Phrase':<30} | {'Detected Intent':<20} | {'Score'}")
print("-" * 65)

for phrase in test_phrases:
    scores = {}
    for intent, data in OFFLINE_INTENTS.items():
        score = calculate_intent_score(phrase, data)
        if score > 0:
            scores[intent] = score
    
    best_intent = max(scores, key=scores.get) if scores else "None"
    best_score = scores.get(best_intent, 0)
    
    print(f"{phrase:<30} | {best_intent:<20} | {best_score}")

print("\nVerification Complete.")
