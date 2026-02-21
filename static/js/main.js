/**
 * PlacementPro - Placement Eligibility Chatbot
 * Handles eligibility checking and FAQ responses
 */

// 1. PlacementBot Logic
async function sendMessage() {
    const input = document.getElementById('user-msg');
    const content = document.getElementById('chat-content');
    const message = input.value.trim();

    if (!message) return;

    // Append User Message to UI
    appendMessage('You', message, 'text-end text-primary');
    input.value = '';

    try {
        // Send request to Flask /ask_bot route
        const response = await fetch('/ask_bot', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        });

        if (!response.ok) throw new Error('Network response was not ok');

        const data = await response.json();

        // Format the response for better readability
        const formattedResponse = formatBotResponse(data.response);
        
        // Append Bot Response to UI
        appendMessage('Bot', formattedResponse, 'bg-dark text-white p-2 rounded shadow-sm mb-2', true);
    } catch (error) {
        console.error('Error:', error);
        appendMessage('Bot', '❌ Sorry, I am having trouble connecting. Try again later.', 'text-danger');
    }

    // Auto-scroll to bottom
    content.scrollTop = content.scrollHeight;
}

// Helper function to add messages to the chat box
function appendMessage(sender, text, className, isHtml = false) {
    const content = document.getElementById('chat-content');
    let msgHtml;
    
    if (isHtml) {
        msgHtml = `
            <div class="mb-3">
                <strong class="${sender === 'You' ? 'text-primary' : 'text-success'}">${sender}:</strong>
                <div class="${className}" style="margin-top: 5px;">
                    ${text}
                </div>
            </div>
        `;
    } else {
        msgHtml = `
            <div class="mb-2">
                <p class="small mb-0 ${className}">
                    <strong>${sender}:</strong> ${text}
                </p>
            </div>
        `;
    }
    
    content.innerHTML += msgHtml;
}

// Format bot response with markdown-like styling
function formatBotResponse(response) {
    let html = response
        // Replace ** with bold
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
        // Replace newlines with <br>
        .replace(/\n/g, '<br>')
        // Replace emojis and special formatting
        .replace(/✅/g, '✅')
        .replace(/❌/g, '❌')
        .replace(/⚠️/g, '⚠️')
        .replace(/🏢/g, '🏢')
        .replace(/📊/g, '📊')
        .replace(/📋/g, '📋')
        .replace(/🤖/g, '🤖')
        .replace(/🎯/g, '🎯');
    
    return html;
}

// 2. UI Toggles
function toggleChat() {
    const chatBox = document.getElementById('chat-box');
    chatBox.classList.toggle('d-none');
}

// 3. Enter Key Support for Chat
document.addEventListener('DOMContentLoaded', () => {
    const userInput = document.getElementById('user-msg');
    if (userInput) {
        userInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
    }
    
    // Optional: Send initial greeting
    setTimeout(() => {
        appendMessage('Bot', '👋 Welcome to PlacementBot! I can check your eligibility for companies or answer placement FAQs. Type "check my eligibility" to get started!', 'bg-dark text-white p-2 rounded shadow-sm mb-2');
    }, 500);
});