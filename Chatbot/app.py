from flask import Flask, render_template, request, jsonify
import requests
import uuid
import json
import os
from datetime import datetime

app = Flask(__name__)

base_url = 'http://localhost:8080'
CHAT_HISTORY_FILE = 'chat_history.json'

# Load chat history from file
def load_chat_history():
    if os.path.exists(CHAT_HISTORY_FILE):
        with open(CHAT_HISTORY_FILE, 'r') as f:
            return json.load(f)
    return {}

# Save chat history to file
def save_chat_history(history):
    with open(CHAT_HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2)

# Initialize chat history
chat_history = load_chat_history()

# Generate smart suggestions based on conversation context
def generate_suggestions(context, user_input, conversation_history):
    suggestions = []
    
    # Common helpful suggestions
    general_suggestions = [
        "Tell me more about that",
        "Can you explain it differently?",
        "What do you think about this?",
        "Help me understand better",
        "Give me an example"
    ]
    
    # Context-based suggestions
    lower_input = user_input.lower()
    
    if any(word in lower_input for word in ['code', 'programming', 'python', 'javascript', 'error']):
        suggestions.extend([
            "Show me the code example",
            "Debug this for me",
            "Best practices for this?",
            "Alternative approach?"
        ])
    
    if any(word in lower_input for word in ['write', 'essay', 'email', 'letter', 'draft']):
        suggestions.extend([
            "Make it more professional",
            "Make it more casual",
            "Add more details",
            "Shorten it"
        ])
    
    if any(word in lower_input for word in ['explain', 'how', 'what is', 'describe']):
        suggestions.extend([
            "Simplify it",
            "More technical details",
            "Real-world example?",
            "Key takeaways?"
        ])
    
    if any(word in lower_input for word in ['help', 'stuck', 'problem', 'issue']):
        suggestions.extend([
            "Step by step guide",
            "Troubleshooting tips",
            "Common solutions",
            "Best way to fix?"
        ])
    
    if any(word in lower_input for word in ['learn', 'study', 'understand', 'tutorial']):
        suggestions.extend([
            "Where to start?",
            "Resources to learn",
            "Practice exercises",
            "Study plan?"
        ])
    
    # Return 3-4 unique suggestions
    import random
    all_suggestions = suggestions + general_suggestions
    return random.sample(all_suggestions, min(4, len(all_suggestions)))

def get_server_health():
    try:
        response = requests.get(f'{base_url}/health')
        return response.json()
    except:
        return {'status': 'error', 'message': 'Cannot connect to server'}

def post_completion(context, user_input):
    prompt = f"{context}\nUser: {user_input}\nElli:"
    data = {
        'prompt': prompt,
        'temperature': 0.8,
        'top_k': 35,
        'top_p': 0.95,
        'n_predict': 400,
        'stop': ["</s>", "Elli:", "User:"]
    }
    headers = {'Content-Type': 'application/json'}
    try:
        response = requests.post(f'{base_url}/completion', json=data, headers=headers)
        if response.status_code == 200:
            return response.json()['content'].strip()
        else:
            return "Error processing your request. Please try again."
    except:
        return "Error: Cannot connect to the chat server. Please check if the server is running."

def update_context(context, user_input, assistant_response):
    return f"{context}\nUser: {user_input}\nElli: {assistant_response}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/health')
def health():
    return jsonify(get_server_health())

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_input = data.get('message', '')
    session_id = data.get('session_id', str(uuid.uuid4()))
    
    if not user_input:
        return jsonify({'error': 'Message is required'}), 400
    
    # Get or initialize context for this session
    context = data.get('context', "You are Eli, a friendly and helpful AI assistant. You have a warm, conversational tone and provide thoughtful, personalized responses.")
    
    assistant_response = post_completion(context, user_input)
    new_context = update_context(context, user_input, assistant_response)
    
    # Save to chat history
    timestamp = datetime.now().isoformat()
    if session_id not in chat_history:
        chat_history[session_id] = {
            'created_at': timestamp,
            'messages': []
        }
    
    chat_history[session_id]['messages'].append({
        'timestamp': timestamp,
        'user': user_input,
        'assistant': assistant_response
    })
    chat_history[session_id]['last_updated'] = timestamp
    save_chat_history(chat_history)
    
    # Generate smart suggestions
    conversation_history = chat_history[session_id]['messages']
    suggestions = generate_suggestions(new_context, user_input, conversation_history)
    
    return jsonify({
        'response': assistant_response,
        'context': new_context,
        'session_id': session_id,
        'suggestions': suggestions
    })

@app.route('/api/history', methods=['GET'])
def get_history():
    session_id = request.args.get('session_id')
    if session_id and session_id in chat_history:
        return jsonify(chat_history[session_id])
    return jsonify({'messages': []})

@app.route('/api/history/sessions', methods=['GET'])
def get_sessions():
    sessions = []
    for sid, data in chat_history.items():
        # Get preview from first user message
        preview = "New conversation"
        if data['messages']:
            first_msg = data['messages'][0]['user']
            preview = first_msg[:50] + "..." if len(first_msg) > 50 else first_msg
        
        sessions.append({
            'session_id': sid,
            'preview': preview,
            'created_at': data.get('created_at', ''),
            'last_updated': data.get('last_updated', ''),
            'message_count': len(data['messages'])
        })
    
    # Sort by last updated, newest first
    sessions.sort(key=lambda x: x['last_updated'], reverse=True)
    return jsonify(sessions)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
