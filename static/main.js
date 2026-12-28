// 404 return
function skipLoadAndReturn() {
    sessionStorage.setItem('skipLoad', '1');
    window.location.href = '/';
}

// Navigation
function navigate(tabId) {
    document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
    document.getElementById(tabId).classList.add('active');
    const banner = document.querySelector('.terminal-banner');
    if (tabId === 'terminal-content') {
        banner.hidden = false;
    } else {
        banner.hidden = true;
    }

    // Update path bar (each tab names its own path in data-path)
    document.querySelector('.terminal-path').textContent = document.getElementById(tabId).dataset.path;
}

// Commands
function processCommand(command) {
    const outputDisplay = document.querySelector('.output-display');
    let response = '';
    const raw = command.trim();
    command = raw.toLowerCase();

    if (command.startsWith('search ')) {
        searchWeb(raw.slice(7).trim());
        return;
    }

    const greetings = ['hey', 'hi', 'hello'];

    if (command === 'help') {
        response = 'available commands: root, worlds, search, logs, about, changelog, todo, misc, theme, ls, pwd, whoami, clear';
    } else if (command === 'root') {
        navigate('terminal-content');
        response = 'navigating to root...';
    } else if (command === 'worlds') {
        navigate('virtual_worlds');
        response = 'navigating to virtual worlds...';
    } else if (command === 'logs') {
        navigate('credits-content');
        response = 'navigating to logs...';
    } else if (command === 'theme') {
        const dark = document.documentElement.dataset.theme !== 'dark';
        setTheme(dark ? 'dark' : 'light');
        response = dark ? 'dark mode on' : 'dark mode off';
    } else if (command === 'about') {
        openPopup('popup-about');
        response = 'opening about popup...';
    } else if (command === 'changelog') {
        openPopup('popup-changelog');
        response = 'opening changelog popup...';
    } else if (command === 'todo') {
        openPopup('popup-todo');
        response = 'opening todo popup...';
    } else if (command === 'misc') {
        openPopup('popup-misc');
        response = 'opening misc popup...';
    } else if (command === 'clear') {
        outputDisplay.innerHTML = '';
        response = 'terminal cleared';
    } else if (command === 'search') {
        navigate('terminals');
        response = 'navigating to search...';
    } else if (command === 'ls') {
        response = [
            'root/', 'index.html', 'nav.js', 'main.js', 'style.css', 'script.js',
            'images/', 'static/', 'templates/', 'src/', 'logs/', 'requirements.txt', '.env'
        ].join('\n');
    } else if (command === 'pwd') {
        response = 'Ivira/';
    } else if (command === 'whoami') {
        response = 'Ivira AI Assistant';
    } else if (greetings.includes(command)) {
        response = 'hey there! what can i help you with?';
    } else if (command === '') {
        response = 'enter a command...';
    } else {
        askAssistant(raw);
        return;
    }

    if (response) print(response);
}

// Add a line to the output box
function print(text) {
    const outputDisplay = document.querySelector('.output-display');
    const line = document.createElement('div');
    line.textContent = text; // textContent: nothing typed or returned is run as HTML
    outputDisplay.appendChild(line);
    outputDisplay.scrollTop = outputDisplay.scrollHeight;
    return line;
}

// Call the FastAPI backend and show errors in the terminal
async function callApi(url, options) {
    const res = await fetch(url, options);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail ? JSON.stringify(data.detail) : `server error ${res.status}`);
    return data;
}

function describe(item) {
    if (typeof item === 'string') return item;
    return [item.title, item.url || item.href].filter(Boolean).join(' - ') || JSON.stringify(item);
}

async function askAssistant(query) {
    print('> ' + query);
    const line = print('thinking...');
    thinking++;
    updateDoll();
    try {
        const data = await callApi('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });
        line.textContent = data.response;
        (data.citations || []).forEach(c => print('  source: ' + describe(c)));
    } catch (err) {
        line.textContent = 'error: ' + err.message;
    } finally {
        thinking--;
        updateDoll();
    }
}

async function searchWeb(query) {
    print('> search ' + query);
    const line = print('searching...');
    try {
        const data = await callApi('/api/search?query=' + encodeURIComponent(query), { method: 'POST' });
        line.textContent = data.citations.length ? 'results:' : 'no results';
        data.citations.forEach(r => print('  ' + describe(r)));
    } catch (err) {
        line.textContent = 'error: ' + err.message;
    }
}

// Light / dark mode, remembered between visits
function setTheme(theme) {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem('theme', theme); } catch (e) {}
    const toggle = document.querySelector('[data-command="theme"]');
    if (toggle) toggle.textContent = theme === 'dark' ? 'light mode' : 'dark mode';
}

// Pagedoll: thinking beats typing, typing beats idle
let thinking = 0;   // replies still being waited on
let typing = false;
let typingTimer;

function updateDoll() {
    const doll = document.querySelector('.pagedoll');
    if (doll) doll.dataset.state = thinking ? 'thinking' : typing ? 'typing' : 'idle';
}

document.addEventListener('input', (event) => {
    if (event.target.id !== 'command-input') return;
    clearTimeout(typingTimer);
    typing = event.target.value !== '';
    typingTimer = setTimeout(() => { typing = false; updateDoll(); }, 1500);
    updateDoll();
});

document.addEventListener('keydown', (event) => {
    if (event.key !== 'Enter' || event.target.id !== 'command-input') return;
    typing = false;
    updateDoll();
});

// Popup functions
function openPopup(id) {
    const popup = document.getElementById(id);
    if (popup) {
        popup.style.display = 'block';
    }
}

function closePopup(id) {
    const popup = document.getElementById(id);
    if (popup) {
        popup.style.display = 'none';
    }
}

// Initialize system
function initializeSystem() {
    updateDateTime();
    setInterval(updateDateTime, 1000);
    updateProcessCount();
    setInterval(updateProcessCount, 5000);

    // Initialize input field
    const inputField = document.getElementById('command-input');
    if (inputField) {
        inputField.addEventListener('keypress', function(event) {
            if (event.key === 'Enter') {
                const command = this.value;
                processCommand(command);
                this.value = '';
            }
        });
    }
}

// Update datetime
function updateDateTime() {
    const now = new Date();
    const dateStr = now.toISOString().split('T')[0];
    const timeStr = now.toISOString().split('T')[1].substring(0, 8);
    document.getElementById('datetime').textContent = `${dateStr} ${timeStr}`;
}

// Update process count
function updateProcessCount() {
    const count = 1;
    document.getElementById('process-count').textContent = count;
}

// Sidebar clicks run the matching command
document.addEventListener('click', (event) => {
    const item = event.target.closest('[data-command]');
    if (!item) return;
    event.preventDefault();
    processCommand(item.dataset.command);
});

// Initialize the page
document.addEventListener('DOMContentLoaded', () => {
    const SITE_VERSION = "v0.1";
    const versionEl = document.getElementById('site-version');
    if (versionEl) versionEl.textContent = SITE_VERSION;
    setTheme(document.documentElement.dataset.theme || 'light');

    // Check if loading screen should be skipped
    const loadingScreen = document.getElementById('loadingScreen');
    if (!loadingScreen) return;

    if (sessionStorage.getItem('skipLoad') === '1') {
        loadingScreen.style.display = 'none';
        document.querySelector('.holy-numbers').classList.add('visible');
        initializeSystem();
        sessionStorage.removeItem('skipLoad');
        return;
    }

    // Normal loading screen logic
    const loadingBar = document.querySelector('.loading-bar');
    const loadingText = document.querySelector('.loading-text');
    let progress = 0;

    const loadingMessages = [
        "establishing connection to the network...",
        "oh hey there lol",
        "encrypting communication...",
        "what're you doing here?",
        "initializing protocols...",
        "loading interface..."
    ];

    const loadingInterval = setInterval(() => {
        progress += Math.random() * 15;
        if (progress >= 100) {
            progress = 100;
            clearInterval(loadingInterval);

            setTimeout(() => {
                loadingScreen.style.opacity = '0';
                setTimeout(() => {
                    loadingScreen.style.display = 'none';
                    document.querySelector('.holy-numbers').classList.add('visible');
                    initializeSystem();
                }, 1000);
            }, 500);
        }

        loadingBar.style.width = `${progress}%`;
        const messageIndex = Math.min(
            Math.floor((progress / 100) * loadingMessages.length),
            loadingMessages.length - 1
        );
        loadingText.textContent = loadingMessages[messageIndex];
    }, 200);
});

// Drag and drop for popups
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-draggable="true"]').forEach(el => {
        let isDragging = false;
        let startX, startY, initialLeft, initialTop;

        el.addEventListener('mousedown', (e) => {
            if (!e.target.closest('[data-drag-handle]') || e.target.closest('.close-popup')) return;
            
            isDragging = true;
            startX = e.clientX;
            startY = e.clientY;
            initialLeft = el.offsetLeft;
            initialTop = el.offsetTop;
            el.style.cursor = 'grabbing';
        });

        document.addEventListener('mousemove', (e) => {
            if (!isDragging) return;
            const dx = e.clientX - startX;
            const dy = e.clientY - startY;
            el.style.left = `${initialLeft + dx}px`;
            el.style.top = `${initialTop + dy}px`;
        });

        document.addEventListener('mouseup', () => {
            if (isDragging) {
                isDragging = false;
                el.style.cursor = 'grab';
            }
        });
    });
});