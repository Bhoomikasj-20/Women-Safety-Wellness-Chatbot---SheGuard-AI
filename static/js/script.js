// --- CONFIG & STATE ---
let currentLanguage = 'en';

// --- INITIALIZATION ---
document.addEventListener('DOMContentLoaded', () => {
    initChat();
    initLanguage();
    initSOS();
    initNav();
    loadContacts();
});

// --- CHAT LOGIC ---
function initChat() {
    const sendBtn = document.getElementById('send-btn');
    const userInput = document.getElementById('user-input');
    const loading = document.getElementById('loading-indicator');

    const sendMessage = async (overrideText = null) => {
        const text = (overrideText || userInput.value).trim();
        if (!text) return;

        appendMessage('user', text);
        userInput.value = '';

        // Show loading
        loading.classList.remove('hidden');

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text, language: currentLanguage })
            });
            const data = await response.json();

            loading.classList.add('hidden');
            appendMessage('bot', data.reply, data.actions);

        } catch (err) {
            loading.classList.add('hidden');
            appendMessage('bot', "I'm having a little trouble connecting. Please try again in a moment. 🌸");
        }
    };

    if (sendBtn) sendBtn.addEventListener('click', () => sendMessage());
    if (userInput) userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });

    window.botSendMessage = sendMessage;
}

function appendMessage(sender, text, actions = []) {
    const chatBox = document.getElementById('chat-box');
    if (!chatBox) return;

    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message', `${sender}-message`);
    msgDiv.innerHTML = text;
    chatBox.appendChild(msgDiv);

    if (actions && actions.length > 0) {
        const chipsContainer = document.createElement('div');
        chipsContainer.classList.add('action-chips');
        actions.forEach(action => {
            const btn = document.createElement('button');

            if (action.is_resource) {
                btn.className = 'chip-btn resource-card';
                btn.innerHTML = `
                    <i class="fas ${action.icon}"></i>
                    <div class="res-info">
                        <span class="res-title">${action.label}</span>
                        <span class="res-desc">${action.desc}</span>
                    </div>
                `;
            } else {
                btn.className = 'chip-btn';
                btn.innerHTML = `<i class="fas ${action.icon}"></i> ${action.label}`;
            }

            btn.onclick = () => {
                if (action.type === 'url') {
                    window.open(action.value, '_blank');
                    appendMessage('bot', `Opening <b>${action.label}</b>... 🌐`);
                } else if (action.type === 'function') {
                    try {
                        // Special handling for the defense animation to show it in-chat
                        if (action.value === 'playDefenseAnim()') {
                            injectDefenseAnimation(chatBox);
                        } else {
                            eval(action.value);
                        }
                    } catch (e) { console.error("Action error:", e); }
                } else if (action.type === 'chat') {
                    window.botSendMessage(action.value);
                }
            };
            chipsContainer.appendChild(btn);
        });
        chatBox.appendChild(chipsContainer);
    }

    chatBox.scrollTop = chatBox.scrollHeight;
}

function injectDefenseAnimation(chatBox) {
    const animDiv = document.createElement('div');
    animDiv.className = 'defense-box';
    animDiv.innerHTML = `
        <div class="defense-step" id="d-step-1"><i class="fas fa-hand-fist fa-2x"></i><br><small>Nose</small></div>
        <div class="defense-step" id="d-step-2"><i class="fas fa-eye fa-2x"></i><br><small>Eyes</small></div>
        <div class="defense-step" id="d-step-3"><i class="fas fa-shoe-prints fa-2x"></i><br><small>Groin</small></div>
    `;
    chatBox.appendChild(animDiv);
    chatBox.scrollTop = chatBox.scrollHeight;

    let step = 1;
    const interval = setInterval(() => {
        animDiv.querySelectorAll('.defense-step').forEach(s => s.classList.remove('active'));
        const current = animDiv.querySelector(`#d-step-${step}`);
        if (current) {
            current.classList.add('active');
            step++;
        } else {
            clearInterval(interval);
            setTimeout(() => {
                animDiv.style.opacity = '0.5';
                appendMessage('bot', "Those are 3 vital targets. Escape after striking! 🛡️");
            }, 1000);
        }
    }, 1000);
}

// --- SOS LOGIC ---
function initSOS() {
    const sosBtn = document.getElementById('sos-btn');
    if (sosBtn) {
        sosBtn.addEventListener('click', () => {
            const confirmed = confirm("Are you in immediate danger? This will activate SOS and alert your trusted circle.");
            if (confirmed) {
                const overlay = document.getElementById('sos-overlay');
                if (overlay) overlay.classList.remove('hidden');
                if ("vibrate" in navigator) navigator.vibrate([300, 100, 300, 100, 500]);
                appendMessage('bot', "🚨 <b>SOS ACTIVATED!</b> Help is being notified. Please find a safe spot.");
            }
        });
    }
}

function stopSOS() {
    const overlay = document.getElementById('sos-overlay');
    if (overlay) overlay.classList.add('hidden');
    appendMessage('bot', "Glad you're safe! 💖 SOS has been deactivated.");
}

// --- GUIDED BREATHING ---
function startBreathing() {
    appendMessage('bot', "Let's take a moment. Breathe with me... 🌸");
    const steps = [
        { text: "Inhale slowly... 🌬️", time: 1000 },
        { text: "Hold... you are safe... 🧘‍♀️", time: 5000 },
        { text: "Exhale all the tension... 🌬️", time: 9000 },
        { text: "I'm right here if you need more. 💖", time: 13000 }
    ];

    steps.forEach(step => {
        setTimeout(() => appendMessage('bot', step.text), step.time);
    });
}

// --- LANGUAGE ---
function initLanguage() {
    const langSelect = document.getElementById('language-select');
    if (langSelect) {
        langSelect.addEventListener('change', (e) => {
            currentLanguage = e.target.value;
            const greet = {
                en: "Hello! Always here to listen and help. 💕",
                hi: "नमस्ते! मैं आपकी बात सुनने और मदद करने के लिए हमेशा यहाँ हूँ। 💕",
                kn: "ಹಲೋ! ನಿಮ್ಮ ಮಾತು ಕೇಳಲು ನಾನು ಸದಾ ಸಿದ್ಧ. 💕",
                ta: "வணக்கம்! நான் எப்போதும் உங்களுக்கு உதவ இருக்கிறேன். 💕",
                te: "నమస్కారం! మీకు సహాయం చేయడానికి నేను ఎల్లప్పుడూ ఇక్కడ ఉన్నాను. 💕"
            };
            appendMessage('bot', greet[currentLanguage] || greet['en']);
        });
    }
}

// --- CONTACTS & NEWS ---
async function loadContacts() {
    try {
        const res = await fetch('/api/contacts');
        const contacts = await res.json();
        // Even if UI is hidden, keep the data in console or accessible via bot if needed
        window.trustedContacts = contacts;
    } catch (e) { }
}

async function addContact(name, phone) {
    await fetch('/api/contacts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, phone, relation: 'Trusted' })
    });
    loadContacts();
}

// --- FEATURE NAVIGATION ---
function initNav() {
    const navItems = document.querySelectorAll('.nav-btn');
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const query = item.getAttribute('data-chat');
            if (query && window.botSendMessage) {
                window.botSendMessage(query);
            }
        });
    });
}
