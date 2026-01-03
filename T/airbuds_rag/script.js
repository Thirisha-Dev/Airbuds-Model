const API_URL = "http://127.0.0.1:8000";

document.addEventListener('DOMContentLoaded', () => {
    fetchProducts();
    setupChat();
});

async function fetchProducts() {
    try {
        const response = await fetch(`${API_URL}/products`);
        const products = await response.json();
        renderProducts(products);
    } catch (error) {
        console.error('Error fetching products:', error);
    }
}

function renderProducts(products) {
    const grid = document.getElementById('product-grid');
    grid.innerHTML = products.map(product => `
        <div class="product-card">
            <div class="product-name">${product.name}</div>
            <div class="product-price">${product.price}</div>
            <div class="product-desc" style="font-size: 0.9em; margin-bottom: 15px; color: #ccc;">${product.description.substring(0, 80)}...</div>
            <ul class="product-features">
                ${product.features.slice(0, 3).map(f => `<li>${f}</li>`).join('')}
            </ul>
        </div>
    `).join('');
}

function setupChat() {
    const sendBtn = document.getElementById('send-btn');
    const input = document.getElementById('user-input');

    const handleSend = async () => {
        const query = input.value.trim();
        if (!query) return;

        addMessage(query, 'user');
        input.value = '';
        input.disabled = true;

        // Show typing indicator or something? 
        // For now just wait.

        try {
            const response = await fetch(`${API_URL}/query`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ query })
            });
            const data = await response.json();

            setTimeout(() => {
                addMessage(data.answer, 'bot');
                input.disabled = false;
                input.focus();
            }, 600); // Fake delay for natural feel

        } catch (error) {
            console.error('Error querying RAG:', error);
            addMessage("Sorry, I'm having trouble connecting to my brain right now.", 'bot');
            input.disabled = false;
        }
    };

    sendBtn.addEventListener('click', handleSend);
    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleSend();
    });
}

function addMessage(text, sender) {
    const container = document.getElementById('chat-messages');
    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message', sender);

    // Allow bold text rendering from markdown-like syntax
    const formattedText = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    msgDiv.innerHTML = formattedText;

    container.appendChild(msgDiv);
    container.scrollTop = container.scrollHeight;
}

function scrollToChat() {
    document.getElementById('chat-interface').scrollIntoView({ behavior: 'smooth' });
}
