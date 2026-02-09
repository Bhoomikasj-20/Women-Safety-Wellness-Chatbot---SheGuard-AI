from flask import Flask, render_template, request, jsonify
import json
import os
import random
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# --- GEMINI CONFIGURATION (OPTIONAL) ---
api_key = os.getenv("GOOGLE_API_KEY")
model = None
if api_key and api_key.strip():
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
    except Exception as e:
        print(f"Gemini Init Error: {e}")

# Data handling
DATA_DIR = "data"
CONTACTS_FILE = os.path.join(DATA_DIR, "contacts.json")
os.makedirs(DATA_DIR, exist_ok=True)

if not os.path.exists(CONTACTS_FILE):
    with open(CONTACTS_FILE, "w") as f:
        json.dump([
            {"name": "Emergency Services", "phone": "112", "relation": "National"},
            {"name": "Women Helpline", "phone": "1091", "relation": "Support"}
        ], f)

# --- CENTRALIZED RESOURCE DATABASE ---
RESOURCE_LIBRARY = {
    "safety": [
        {"title": "Self-Defense Basics", "desc": "Essential physical techniques every woman should know.", "url": "https://www.youtube.com/watch?v=KVpxP3ZZtAc", "icon": "fa-user-ninja"},
        {"title": "Legal Rights (India)", "desc": "Knowledge is power. Learn about laws protecting women.", "url": "https://cdnbbsr.s3waas.gov.in/s3672ad61570773d27453392ed9420ed67/uploads/2021/08/2021081926.pdf", "icon": "fa-scale-balanced"},
        {"title": "Cyber Safety Tips", "desc": "Stay safe in the digital world.", "url": "https://www.cybercrime.gov.in/", "icon": "fa-shield-halved"}
    ],
    "wellness": [
        {"title": "Guided 5-Min Meditation", "desc": "A quick session to ground yourself.", "url": "https://www.youtube.com/watch?v=inpok4MKVLM", "icon": "fa-spa"},
        {"title": "Emotional Health Guide", "desc": "Tools for managing stress and anxiety.", "url": "https://www.womenshealth.gov/mental-health", "icon": "fa-heart-pulse"},
        {"title": "Daily Journaling", "desc": "Prompts to help you process your day.", "url": "https://dayoneapp.com/blog/journaling-prompts-for-mental-health/", "icon": "fa-book-open-reader"}
    ],
    "empowerment": [
        {"title": "Career Negotiation", "desc": "How to ask for the salary you deserve.", "url": "https://www.themuse.com/advice/how-to-negotiate-salary-37-tips-you-need-to-know", "icon": "fa-hand-holding-dollar"},
        {"title": "Public Speaking Confidence", "desc": "Tips to own any room you enter.", "url": "https://www.youtube.com/watch?v=tShavGuo0_E", "icon": "fa-microphone-lines"},
        {"title": "Women in Tech", "desc": "Resources to grow in the technology sector.", "url": "https://www.womenwhocode.com/", "icon": "fa-code"}
    ],
    "yoga": [
        {"title": "Yoga for Beginners", "desc": "Gentle 15-minute morning flow.", "url": "https://www.youtube.com/watch?v=v7AYKMP6rOE", "icon": "fa-person-falling-burst"},
        {"title": "Stress Relief Yoga", "desc": "Unwind and release tension from your body.", "url": "https://www.youtube.com/watch?v=sTANio_2E0Q", "icon": "fa-wind"}
    ]
}

# --- MULTILINGUAL INTENT & RESPONSE LIBRARY ---
OFFLINE_INTENTS = {
    "greeting": {
        "keywords": ["hi", "hello", "hey", "namaste", "vanakkam", "namaskara", "namaskaram", "hola", "greetings", "good morning", "good evening", "yo", "sup"],
        "phrases": ["hello there", "hi bot", "hey sheguard", "anybody here", "good morning", "good afternoon", "good evening"],
        "responses": {
            "en": [
                "Hello! I'm SheGuard, your safety and wellness companion. How can I support you today? 🌸", 
                "Hi there! It's good to see you. I'm here to help you. What's on your mind? 💕",
                "Hi! I'm SheGuard. Whether you need safety advice, emotional support, or just a boost of confidence, I'm here. How are you feeling?"
            ],
            "hi": ["नमस्ते! मैं SheGuard हूँ, आपकी सुरक्षा और स्वास्थ्य साथी। मैं आज आपकी कैसे मदद कर सकती हूँ? 🌸", "हेलो! आपसे मिलकर अच्छा लगा। मैं यहाँ आपकी सहायता के लिए हूँ। 💕"],
            "kn": ["ನಮಸ್ಕಾರ! ನಾನು SheGuard, ನಿಮ್ಮ ಸುರಕ್ಷತೆ ಮತ್ತು ಆರೋಗ್ಯದ ಒಡನಾಡಿ. ನಾನು ಇಂದು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಲಿ? 🌸", "ಹಲೋ! ನಿಮ್ಮನ್ನು ನೋಡಿ ಸಂತೋಷವಾಯಿತು. ನಾನು ಇಲ್ಲಿದ್ದೇನೆ ನಿಮಗೆ ಸಹಾಯ ಮಾಡಲು. 💕"],
            "te": ["నమస్కారం! నేను SheGuard, మీ రక్షణ మరియు ఆరోగ్య తోడు. ఈరోజు నేను మీకు ఎలా సహాయపడగలను? 🌸", "హలో! మిమ్మల్ని చూడటం సంతోషంగా ఉంది. నేను ఇక్కడ ఉన్నాను మీకు సహాయం చేయడానికి 💕"],
            "ta": ["வணக்கம்! நான் SheGuard, உங்கள் பாதுகாப்பு மற்றும் ஆரோக்கிய துணை. இன்று நான் உங்களுக்கு எப்படி உதவ முடியும்? 🌸", "ஹலோ! உங்களைப் பார்த்ததில் மகிழ்ச்சி. நான் இங்கே இருக்கிறேன் உங்களுக்கு உதவ. 💕"]
        },
        "actions": [
            {"label": "Safety Tips", "type": "chat", "value": "Show me safety tips", "icon": "fa-shield-heart"},
            {"label": "Motivation", "type": "chat", "value": "I need motivation", "icon": "fa-bolt"}
        ],
        "follow_up": None
    },
    "safety_emergency": {
        "keywords": ["help", "danger", "emergency", "unsafe", "sos", "attack", "scared", "followed", "harassment", "police", "fire", "watched", "stalked", "threat", "violence", "stalking", "protection", "uncomfortable", "watching", "follow", "followed", "danger", "safe"],
        "phrases": ["someone is following me", "i feel unsafe", "i am scared", "i'm being followed", "i don't feel safe", "get me out of here", "need help now", "i'm in danger", "someone is watching me", "i am being watched"],
        "responses": {
            "en": [
                "🚨 <b>EMERGENCY MODE ACTIVATED!</b> Please stay calm. 1. Find a brightly lit public place immediately. 2. Should I trigger the SOS alert for you?", 
                "I am here and monitoring you. 🛡️ Move towards people or enter a shop. If you feel immediate danger, please use the SOS button. Are you in a safe place?",
                "Your safety is my priority. 🚨 If you feel followed, head to a police station or a crowded cafe. Do you want me to alert your trusted contacts?"
            ],
            "hi": ["🚨 <b>आपातकालीन मोड सक्रिय!</b> कृपया शांत रहें। क्या मुझे SOS अलार्म शुरू करना चाहिए?", "मैं यहाँ हूँ। आप अकेली नहीं हैं। 🛡️ भीड़भाड़ वाले इलाके की ओर बढ़ें।"],
            "kn": ["🚨 <b>ತುರ್ತು ಪರಿಸ್ಥಿತಿ ಮೋಡ್ ಸಕ್ರಿಯವಾಗಿದೆ!</b> ದಯವಿಟ್ಟು ಶಾಂತರಾಗಿರಿ. ನಾನು SOS ಅಲಾರಂ ಅನ್ನು ಪ್ರಚೋದಿಸಬೇಕೇ?", "ನಾನು ಇಲ್ಲಿದ್ದೇನೆ. ನೀವು ಏಕಾಂಗಿಯಲ್ಲ. 🛡️ ಜನದಟ್ಟಣೆ ಇರುವ ಪ್ರದೇಶದ ಕಡೆಗೆ ನಡೆಯಿರಿ."],
            "te": ["🚨 <b>అత్యవసర మోడ్ యాక్టివేట్ చేయబడింది!</b> దయచేసి ప్రశాంతంగా ఉండండి. నేను SOS అలారంను ట్రిగ్గర్ చేయాలా?", "నేను ఇక్కడ ఉన్నాను. మీరు ఒంటరి కాదు. 🛡️ రద్దీగా ఉండే ప్రాంతం వైపు వెళ్ళండి."],
            "ta": ["🚨 <b>அவசரகால பயன்முறை செயல்படுத்தப்பட்டது!</b> தயவுசெய்து அமைதியாக இருங்கள். நான் SOS அலாரத்தைத் தூண்ட வேண்டுமா?", "நான் இங்கே இருக்கிறேன். நீங்கள் தனியாக இல்லை. 🛡️ மக்கள் நடமாட்டம் உள்ள பகுதிக்குச் செல்லுங்கள்."]
        },
        "actions": [
            {"label": "Trigger SOS Now", "type": "function", "value": "initSOS()", "icon": "fa-exclamation-triangle"},
            {"label": "Safe Locations", "type": "url", "value": "https://www.google.com/maps/search/police+station+near+me", "icon": "fa-map-location-dot"}
        ],
        "follow_up": "Are you safe right now?"
    },
    "anxiety_stress": {
        "keywords": ["anxious", "stress", "worried", "panic", "fear", "unstable", "shaking", "peace", "stressed", "overwhelmed", "crying", "mood", "low", "unwell", "breathless", "relax", "calm", "down"],
        "phrases": ["i'm anxious", "i'm stressed", "i feel like crying", "my mind is heavy", "i want peace", "help me relax", "i feel overwhelmed", "how do i calm down"],
        "responses": {
            "en": [
                "I hear you. 💕 Take a slow, deep breath in... and out. This feeling will pass. Would you like a grounding exercise?", 
                "It's okay to feel overwhelmed. 🧘‍♀️ Let's focus on the present. Tell me 3 things you can see right now. Should we start breathing together?",
                "I'm here for you. 🌸 Stress can be heavy, but you're not alone. Let's try to lower your heart rate. Would you like to see some relaxation techniques?"
            ],
            "hi": ["मैं यहाँ हूँ। एक गहरी साँस लें। 🌸 सब ठीक हो जाएगा। क्या आप मेरे साथ सांस लेने का व्यायाम करना चाहेंगी?", "ऐसा महसूस करना सामान्य है। अपनी सांस पर ध्यान केंद्रित करें। 🧘‍♀️"],
            "kn": ["ನಾನು ಇಲ್ಲಿದ್ದೇನೆ. ಒಂದು ದೀರ್ಘವಾದ ಉಸಿರನ್ನು ತಗೊಳ್ಳಿ. 🌸 ಎಲ್ಲವೂ ಸರಿಯಾಗುತ್ತದೆ. ನೀವು ನನ್ನೊಂದಿಗೆ ಉಸಿರಾಟದ ವ್ಯಾಯಾಮ ಮಾಡಲು ಬಯಸುವಿರಾ?", "ಹೀಗೆ ಅನ್ನಿಸುವುದು ಸಹಜ. ನಿಮ್ಮ ಉಸಿರಾಟದ ಮೇಲೆ ಗಮನ ಹರಿಸಿ. 🧘‍♀️"],
            "te": ["నేను ఇక్కడ ఉన్నాను. ఒక దీర్ఘ శ్వాస తీసుకోండి. 🌸 అంతా సదురుకుంటుంది. మీరు నాతో శ్వాస వ్యాయామం చేయాలనుకుంటున్నారా?", "ఇలా అనిపించడం సహజమే. మీ శ్వాసపై దృష్టి పెట్టండి. 🧘‍♀️"],
            "ta": ["நான் இங்கே இருக்கிறேன். ஒரு ஆழ்ந்த மூச்சை எடுங்கள். 🌸 எல்லாம் சரியாகிவிடும். நீங்கள் என்னுடன் சுவாசப் பயிற்சி செய்ய விரும்புகிறீர்களா?", "இப்படி உணருவது இயல்பானது. உங்கள் சுவாசத்தில் கவனம் செலுத்துங்கள். 🧘‍♀️"]
        },
        "actions": [
            {"label": "Start Breathing", "type": "function", "value": "startBreathing()", "icon": "fa-wind"},
            {"label": "Relaxation Video", "type": "url", "value": "https://www.youtube.com/watch?v=inpok4MKVLM", "icon": "fab fa-youtube"}
        ],
        "follow_up": "Do you feel any better?"
    },
    "sadness": {
        "keywords": ["sad", "unhappy", "crying", "depressed", "lonely", "hurt", "pain", "hopeless", "broken", "miserable", "emotional"],
        "phrases": ["i feel sad", "i'm feeling low", "i'm so lonely", "i can't stop crying", "everything hurts", "i feel empty"],
        "responses": {
            "en": [
                "I'm so sorry you're feeling this way. 💕 It's okay to not be okay. I'm here to listen. Do you want to talk about it or would you like some motivation?",
                "Sending you a big virtual hug. 🤗 You've survived 100% of your bad days. This too shall pass. What can I do to make you feel a little better?",
                "Your feelings are valid. 🌸 Sometimes just acknowledging them helps. Would you like to see some empowering quotes or try a short meditation?"
            ],
            "hi": ["मुझे दुख है कि आप ऐसा महसूस कर रही हैं। 💕 मैं यहाँ हूँ।", "आप अकेली नहीं हैं। 🌸"],
            "kn": ["ನೀವು ಹೀಗೆ ಭಾವಿಸುತ್ತಿರುವುದಕ್ಕೆ ನನಗೆ ವಿಷಾದವಿದೆ. 💕 ನಾನು ಇಲ್ಲಿದ್ದೇನೆ.", "ನೀವು ಒಬ್ಬಂಟಿಯಲ್ಲ. 🌸"],
            "te": ["మీరు ఇలా భావిస్తున్నందుకు నేను విచారిస్తున్నాను. 💕 నేను ఇక్కడ ఉన్నాను.", "మీరు ఒంటరి కాదు. 🌸"],
            "ta": ["நீங்கள் இப்படி உணர்வதை எண்ணி நான் வருந்துகிறேன். 💕 நான் இங்கே இருக்கிறேன்.", "நீங்கள் தனியாக இல்லை. 🌸"]
        },
        "actions": [
            {"label": "Motivation Boost", "type": "chat", "value": "I need motivation", "icon": "fa-bolt"},
            {"label": "Guided Meditation", "type": "url", "value": "https://www.youtube.com/watch?v=inpok4MKVLM", "icon": "fa-spa"}
        ],
        "follow_up": "I'm right here with you."
    },
    "motivation_confidence": {
        "keywords": ["confidence", "motivation", "low", "uninspired", "success", "power", "strong", "doubt", "insult", "weak", "growth", "goal", "believe", "inspire", "inspiration", "boost"],
        "phrases": ["i need motivation", "i don't feel confident", "i want confidence", "give me a boost", "i can't do this", "i want motivation"],
        "responses": {
            "en": [
                "You are an absolute force of nature! 🚀 Your current situation is just a chapter, not your whole story.", 
                "Believe in yourself as much as I believe in you. 👑 You've already overcome so much. Shall we look at some career tips?",
                "The world needs your light! ✨ Don't let doubt dim your shine. You are capable of amazing things. Want an affirmation?"
            ],
            "hi": ["आप एक अद्धभुत शक्ति हैं! 🚀 अपने आप पर विश्वास रखें।", "अपने आप पर उतना ही विश्वास करें जितना मैं आप पर करता हूँ। 👑"],
            "kn": ["ನೀವು ಅದ್ಭುತ ಶಕ್ತಿಯಾಗಿದ್ದೀರಿ! 🚀 ನಿಮ್ಮ ಮೇಲೆ ನಂಬಿಕೆ ಇಡಿ.", "ನಾನು ನಿಮ್ಮನ್ನು ನಂಬುವಷ್ಟೇ ನೀವು ನಿಮ್ಮನ್ನು ನಂಬಿರಿ. 👑"],
            "te": ["మీరు ఒక అద్భుతమైన శక్తి! 🚀 మీపై నమ్మకం ఉంచండి.", "నేను మిమ్మల్ని నమ్మినంతగా మీరు మిಮ್ಮల్ని నమ్మండి. 👑"],
            "ta": ["நீங்கள் ஒரு அற்புதமான சக்தி! 🚀 உங்கள் மீது நம்பிக்கை வையுங்கள்.", "நான் உங்களை நம்புவது போல் நீங்கள் உங்களை நம்புங்கள். 👑"]
        },
        "actions": [
            {"label": "Affirmation", "type": "chat", "value": "Give me an affirmation", "icon": "fa-sparkles"},
            {"label": "Career Advice", "type": "url", "value": "https://www.themuse.com/advice", "icon": "fa-user-tie"}
        ],
        "follow_up": "Keep going, queen!"
    },
    "self_defense": {
        "keywords": ["defense", "fight", "protect", "pepper spray", "martial arts", "technique", "punch", "kick", "karate", "striking", "protection"],
        "phrases": ["self defense tips", "how to protect myself", "how do i stay safe", "show me defense", "i want to learn to fight"],
        "responses": {
            "en": ["Knowledge is your shield! 👊 <b>Quick Tip:</b> Aim for the eyes or throat if you must strike. Escape is the goal.", "Trust your intuition. 🛡️ If a situation feels wrong, leave immediately. I can show you key defensive moves right here."],
            "hi": ["ज्ञान आपकी ढाल है! 👊 यदि आपको प्रहार करना है तो आंखों या गले पर प्रहार करें।", "अपने अंतर्ज्ञान पर भरोसा करें। 🛡️"],
            "kn": ["ಜ್ಞಾನವೇ ನಿಮ್ಮ ಗುರಾಣಿ! 👊 ನೀವು ಹೊಡೆಯಬೇಕಾದರೆ ಕಣ್ಣು ಅಥವಾ ಗಂಟಲಿಗೆ ಗುರಿ ಇಡಿ.", "ನಿಮ್ಮ ಅಂತಃಪ್ರಜ್ಞೆಯನ್ನು ನಂಬಿ. 🛡️"],
            "te": ["జ్ఞానమే మీ కవచం! 👊 మీరు కొట్టవలసి వస్తే కళ్ళు లేదా గొంతును గురి పెట్టండి.", "మీ అంతర్బుద్ధిని నమ్మండి. 🛡️"],
            "ta": ["அறிவே உங்கள் கேடயம்! 👊 நீங்கள் தாக்க வேண்டியிருந்தால் கண்கள் அல்லது தொண்டையை இலக்காகக் கொள்ளுங்கள்.", "உங்கள் உள்ளுணர்வை நம்புங்கள். 🛡️"]
        },
        "actions": [
            {"label": "Strike Animation", "type": "function", "value": "playDefenseAnim()", "icon": "fa-user-ninja"},
            {"label": "Defense Tutorial", "type": "url", "value": "https://www.youtube.com/watch?v=KVpxP3ZZtAc", "icon": "fab fa-youtube"}
        ],
        "follow_up": "Want to see another move?"
    },
    "yoga_wellness": {
        "keywords": ["yoga", "exercise", "stretch", "fitness", "body", "health", "workout", "asana", "meditation", "show yoga", "yoga guide", "wellness", "breath", "meditate", "stretching", "asanas"],
        "phrases": ["start yoga", "show me yoga", "i want to stretch", "yoga exercises", "yoga for stress", "beginner yoga", "help me stretch", "show yoga guide"],
        "responses": {
            "en": ["Moving your body is a way to love yourself. 🧘‍♀️ Let's clear your mind with some gentle stretches.", "Your health is your greatest power. 🌸 Ready for a beginner yoga flow?", "Connecting your breath and body is a superpower. 🧘‍♀️ Let's start with a gentle 5-minute flow. Ready?", "Yoga is not just about flexibility, it's about inner peace. 🌸 Shall we try some stress-relief poses?"],
            "hi": ["अपनी शरीर को हिलाना खुद से प्यार करने का एक तरीका है। 🧘‍♀️ चलो कुछ स्ट्रेचिंग करते हैं।", "आपका स्वास्थ्य ही आपकी सबसे बड़ी शक्ति है। 🌸", "अपनी सांस और शरीर को जोड़ना एक महाशक्ति है। 🧘‍♀️"],
            "kn": ["ನಿಮ್ಮ ದೇಹವನ್ನು ಚಲಿಸುವುದು ನಿಮ್ಮನ್ನು ಪ್ರೀತಿಸುವ ಒಂದು ಮಾರ್ಗವಾಗಿದೆ. 🧘‍♀️ ಉಸಿರಾಟದ ಜೊತೆಗೆ ಸ್ವಲ್ಪ ವ್ಯಾಯಾಮ ಮಾಡೋಣ.", "ಸೃಜನಶೀಲ ಆರೋಗ್ಯವೇ ಶಕ್ತಿ. 🌸", "ನಿಮ್ಮ ಉಸಿರಾಟ ಮತ್ತು ದೇಹವನ್ನು ಸಂಪರ್ಕಿಸುವುದು ಒಂದು ಅದ್ಭುತ ಶಕ್ತಿ. 🧘‍♀️"],
            "te": ["మీ శరీరాన్ని కదిలించడం మిమ్మల్ని మీరు ప్రేమించుకునే మార్గం. 🧘‍♀️ కాసేపు యోగా చేద్దామా?", "మీ ఆరోగ్యమే మీ మహా శక్తి. 🌸", "మీ శ్వాస మరియు శరీరాన్ని అనుసంధానించడం ఒక గొప్ప శక్తి. 🧘‍♀️"],
            "ta": ["உங்கள் உடலை அசைப்பது உங்களை நேசிப்பதற்கான ஒரு வழியாகும். 🧘‍♀️ சில எளிய யோகாசனங்களைச் செய்வோமா?", "உங்கள் ஆரோக்கியமே உங்கள் மிகப்பெரிய சக்தி. 🌸", "உங்கள் சுவாசம் மற்றும் உடலை இணைப்பது ஒரு சூப்பர் பவர். 🧘‍♀️"]
        },
        "actions": [
            {"label": "Beginner Flow", "type": "url", "value": "https://www.youtube.com/watch?v=v7AYKMP6rOE", "icon": "fa-person-falling-burst"},
            {"label": "Stress Relief Yoga", "type": "url", "value": "https://www.youtube.com/watch?v=sTANio_2E0Q", "icon": "fa-spa"}
        ],
        "follow_up": "Yoga is for everyone!"
    }
}

FALLBACK_MESSAGE = {
    "en": [
        "I'm listening closely. 💕 You mentioned something I'm still learning about. Are you looking for safety tips, emotional support, or maybe some motivation?",
        "I want to make sure I understand you correctly. 🌸 Could you tell me more? I can help with safety, wellness, and career guidance.",
        "Your message is important to me. 🛡️ I'm here to support you. Would you like to explore our safety guidance or perhaps try a relaxation exercise?",
        "I'm not quite sure I caught that, but I'm here! 🌸 Would you like to talk about how you're feeling, or should we look at some empowerment resources?"
    ],
    "hi": ["मैं ध्यान से सुन रही हूँ। 💕 क्या आप सुरक्षा, स्वास्थ्य या करियर के बारे में जानकारी चाहती हैं?", "मैं चाहती हूँ कि आप सुरक्षित और समर्थित महसूस करें। 🌸"],
    "kn": ["ನಾನು ಗಮನವಿಟ್ಟು ಕೇಳುತ್ತಿದ್ದೇನೆ. 💕 ನೀವು ಸುರಕ್ಷತೆ, ಆರೋಗ್ಯ ಅಥವಾ ವೃತ್ತಿಜೀವನದ ಬಗ್ಗೆ ಮಾಹಿತಿ ಬಯಸುವಿರಾ?", "ನೀವು ಸುರಕ್ಷಿತವಾಗಿರಬೇಕೆಂದು ನಾನು ಬಯಸುತ್ತೇನೆ. 🌸"],
    "te": ["నేను శ్రದ್ಧగా వింటున్నాను. 💕 మీరు రక్షణ, ఆరోగ్యం లేదా కెరీర్ గురించి తెలుసుకోవాలనుకుంటున్నారా?", "మీరు సురಕ್ಷಿತంగా ఉండాలని ನಾನು కోరుకుంటున్నాను. 🌸"],
    "ta": ["நான் உன்னிப்பாகக் கேட்டுக்கொண்டிருக்கிறேன். 💕 நீங்கள் பாதுகாப்பு, ஆரோக்கியம் அல்லது தொழில் பற்றி அறிய விரும்புகிறீர்களா?", "நீங்கள் பாதுகாப்பாக இருப்பதை நான் உறுதிப்படுத்த விரும்புகிறேன். 🌸"]
}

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


def get_intent_and_actions(message: str, lang: str):
    message = message.lower().strip()
    scores = {}
    for intent, data in OFFLINE_INTENTS.items():
        score = calculate_intent_score(message, data)
        if score > 0:
            scores[intent] = score
    
    best_intent = max(scores, key=scores.get) if scores else None
    if best_intent and scores[best_intent] < 2:
        best_intent = None

    if best_intent:
        data = OFFLINE_INTENTS[best_intent]
        resource_cards = []
        category_mapping = {"safety_emergency": "safety", "anxiety_stress": "wellness", "motivation_confidence": "empowerment", "self_defense": "safety", "yoga_wellness": "yoga"}
        res_cat = category_mapping.get(best_intent)
        if res_cat and res_cat in RESOURCE_LIBRARY:
            res = random.choice(RESOURCE_LIBRARY[res_cat])
            resource_cards.append({"label": res["title"], "type": "url", "value": res["url"], "icon": res["icon"], "is_resource": True, "desc": res["desc"]})
        return best_intent, resource_cards + data["actions"], data.get("follow_up")
            
    return None, [
        {"label": "Safety Guidance", "type": "chat", "value": "Show me safety tips", "icon": "fa-shield-heart"},
        {"label": "Motivation Boost", "type": "chat", "value": "I need motivation", "icon": "fa-bolt"},
        {"label": "Yoga & Wellness", "type": "chat", "value": "Show yoga guide", "icon": "fa-spa"}
    ], None

def get_bot_response_offline(message: str, lang: str):
    intent, actions, follow_up = get_intent_and_actions(message, lang)
    if intent:
        data = OFFLINE_INTENTS[intent]
        resp_list = data["responses"].get(lang, data["responses"]["en"])
        response = random.choice(resp_list)
        if follow_up:
            response = f"{response}<br><br><small style='color:var(--text-muted); opacity:0.8;'>{follow_up}</small>"
        return response, actions
    fallback_list = FALLBACK_MESSAGE.get(lang, FALLBACK_MESSAGE["en"])
    return random.choice(fallback_list), actions

# --- ROUTES ---
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message", "").strip()
    language = data.get("language", "en")
    if not user_message:
        return jsonify({"reply": "I'm still here. Tell me what's on your mind? 🌸", "actions": []})
    
    # Always try to get intent-based actions first
    _, actions, _ = get_intent_and_actions(user_message, language)
    
    if model:
        try:
            full_prompt = f"System: You are SheGuard. Respond in {language}. Current Language context: {language}. User message: {user_message}"
            response = model.generate_content(full_prompt)
            if response and response.text:
                return jsonify({"reply": response.text, "actions": actions})
        except Exception as e:
            print(f"Gemini Error: {e}")
    
    reply, fallback_actions = get_bot_response_offline(user_message, language)
    return jsonify({"reply": reply, "actions": actions or fallback_actions})

@app.route("/api/contacts", methods=["GET", "POST"])
def manage_contacts():
    if request.method == "GET":
        with open(CONTACTS_FILE, "r") as f:
            return jsonify(json.load(f))
    else:
        new_contact = request.json
        with open(CONTACTS_FILE, "r") as f:
            contacts = json.load(f)
        contacts.append(new_contact)
        with open(CONTACTS_FILE, "w") as f:
            json.dump(contacts, f)
        return jsonify({"status": "success"})

@app.route("/api/contacts/<phone>", methods=["DELETE"])
def delete_contact(phone):
    with open(CONTACTS_FILE, "r") as f:
        contacts = json.load(f)
    contacts = [c for c in contacts if c['phone'] != phone]
    with open(CONTACTS_FILE, "w") as f:
        json.dump(contacts, f)
    return jsonify({"status": "success"})

if __name__ == "__main__":
    app.run(debug=True, port=8000)
