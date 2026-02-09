import random

# Mocking the logic directly since Flask import is messy in test script
def calculate_intent_score(message: str, intent_data: dict):
    score = 0
    message = message.lower().strip()
    msg_words = set(message.split())
    
    # Check for exact phrase matches - high priority
    for phrase in intent_data.get("phrases", []):
        if phrase in message:
            score += (len(phrase.split()) * 10)  # Increased weight for phrases
    
    # Check for keywords
    keyword_matches = 0
    for kw in intent_data.get("keywords", []):
        if kw in msg_words:
            score += 5
            keyword_matches += 1
        elif kw in message:
            score += 2
    
    # Bonus for multiple keyword hits
    if keyword_matches > 1:
        score += (keyword_matches * 2)
        
    return score

# Copied from updated app.py for validation
OFFLINE_INTENTS = {
    "greeting": {
        "keywords": ["hi", "hello", "hey", "namaste", "vanakkam", "namaskara", "namaskaram", "hola", "greetings", "good morning", "good evening", "yo", "sup"],
        "phrases": ["hello there", "hi bot", "hey sheguard", "anybody here", "good morning", "good afternoon", "good evening"],
    },
    "safety_emergency": {
        "keywords": ["help", "danger", "emergency", "unsafe", "sos", "attack", "scared", "followed", "harassment", "police", "fire", "watched", "stalked", "threat", "violence", "stalking", "protection", "uncomfortable", "watching", "follow", "followed", "danger", "safe"],
        "phrases": ["someone is following me", "i feel unsafe", "i am scared", "i'm being followed", "i don't feel safe", "get me out of here", "need help now", "i'm in danger", "someone is watching me", "i am being watched"],
    },
    "anxiety_stress": {
        "keywords": ["anxious", "stress", "worried", "panic", "fear", "unstable", "shaking", "peace", "stressed", "overwhelmed", "crying", "mood", "low", "unwell", "breathless", "relax", "calm", "down"],
        "phrases": ["i'm anxious", "i'm stressed", "i feel like crying", "my mind is heavy", "i want peace", "help me relax", "i feel overwhelmed", "how do i calm down"],
    },
    "sadness": {
        "keywords": ["sad", "unhappy", "crying", "depressed", "lonely", "hurt", "pain", "hopeless", "broken", "miserable", "emotional"],
        "phrases": ["i feel sad", "i'm feeling low", "i'm so lonely", "i can't stop crying", "everything hurts", "i feel empty"],
    },
    "motivation_confidence": {
        "keywords": ["confidence", "motivation", "low", "uninspired", "success", "power", "strong", "doubt", "insult", "weak", "growth", "goal", "believe", "inspire", "inspiration", "boost"],
        "phrases": ["i need motivation", "i don't feel confident", "i want confidence", "give me a boost", "i can't do this", "i want motivation"],
    },
    "self_defense": {
        "keywords": ["defense", "fight", "protect", "pepper spray", "martial arts", "technique", "punch", "kick", "karate", "striking", "protection"],
        "phrases": ["self defense tips", "how to protect myself", "how do i stay safe", "show me defense", "i want to learn to fight"],
    },
    "yoga_wellness": {
        "keywords": ["yoga", "exercise", "stretch", "fitness", "body", "health", "workout", "asana", "meditation", "show yoga", "yoga guide", "wellness", "breath", "meditate", "stretching", "asanas"],
        "phrases": ["start yoga", "show me yoga", "i want to stretch", "yoga exercises", "yoga for stress", "beginner yoga", "help me stretch", "show yoga guide"],
    }
}

test_phrases = [
    "I feel sad",
    "I'm scared",
    "Help me relax",
    "I want motivation",
    "I feel unsafe",
    "Someone is watching me"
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
