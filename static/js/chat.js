const messages = document.querySelector('#messages');
const form = document.querySelector('#chat-form');
const input = document.querySelector('#message-input');

function addMessage(text, sender, id = null) {
  const bubble = document.createElement('div');
  bubble.className = `message ${sender}`;
  bubble.textContent = text;
  messages.appendChild(bubble);
  if (sender === 'bot' && id) {
    const feedback = document.createElement('div');
    feedback.className = 'feedback';
    feedback.innerHTML = '<button type="button" data-rating="helpful">Helpful</button><button type="button" data-rating="not_helpful">Needs improvement</button>';
    feedback.querySelectorAll('button').forEach(button => button.addEventListener('click', async () => {
      await fetch('/api/feedback', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({message_id:id, rating:button.dataset.rating})});
      feedback.textContent = 'Thanks for your feedback.';
    }));
    messages.appendChild(feedback);
  }
  messages.scrollTop = messages.scrollHeight;
}

async function sendMessage(text) {
  const message = text.trim();
  if (!message) return;
  addMessage(message, 'user');
  input.value = '';
  input.disabled = true;
  try {
    const response = await fetch('/api/chat', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({message})});
    const data = await response.json();
    addMessage(data.reply || data.error, 'bot', data.message_id);
  } catch { addMessage('Something went wrong. Please try again.', 'bot'); }
  finally { input.disabled = false; input.focus(); }
}

form.addEventListener('submit', event => { event.preventDefault(); sendMessage(input.value); });
document.querySelectorAll('[data-question]').forEach(button => button.addEventListener('click', () => sendMessage(button.dataset.question)));
document.querySelector('#clear-button').addEventListener('click', async () => { await fetch('/api/clear-history', {method:'POST'}); messages.innerHTML = ''; addMessage('Hi! I’m CampusGuide. What would you like help with?', 'bot'); });

(async () => {
  const response = await fetch('/api/history');
  const history = await response.json();
  if (history.length) history.forEach(item => addMessage(item.message, item.sender, item.sender === 'bot' ? item.id : null));
  else addMessage('Hi! I’m CampusGuide. What would you like help with?', 'bot');
})();
