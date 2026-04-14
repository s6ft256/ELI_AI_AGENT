# Eli Chatbot Web Interface

A modern, responsive web interface for the Eli AI chatbot built with Flask, HTML, CSS, and JavaScript.

## Features

- **Modern UI**: Clean, responsive design with Tailwind CSS
- **Real-time Chat**: Smooth chat experience with typing indicators
- **Server Health Monitoring**: Live server status indicator
- **Session Management**: Maintains conversation context across messages
- **Mobile Responsive**: Works seamlessly on desktop and mobile devices
- **Chat History**: Persistent conversation with timestamps
- **Clear Chat**: Option to clear conversation history

## Prerequisites

- Python 3.7 or higher
- The chat server running on `http://localhost:8080` (from your original `chatter-max.py`)

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the Chat Server**:
   Make sure your original chat server is running:
   ```bash
   python chatter-max.py
   ```

3. **Run the Web Interface**:
   ```bash
   python app.py
   ```

4. **Access the Interface**:
   Open your web browser and navigate to `http://localhost:5000`

## Usage

1. Open the web interface in your browser
2. Type your message in the input field and press Enter or click the send button
3. Eli will respond in real-time
4. Use the clear button to reset the conversation
5. Monitor the server status indicator at the top

## File Structure

```
Chatbot/
├── app.py                 # Flask web server and API endpoints
├── chatter-max.py         # Original chat server (keep running)
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── templates/
    └── index.html        # Web interface HTML
```

## API Endpoints

- `GET /` - Main chat interface
- `GET /api/health` - Check server health
- `POST /api/chat` - Send message and get response

## Configuration

The web interface connects to your chat server at `http://localhost:8080` by default. You can modify this in `app.py`:

```python
base_url = 'http://localhost:8080'  # Change if your server runs elsewhere
```

## Troubleshooting

1. **Server Offline**: Make sure `chatter-max.py` is running on port 8080
2. **Port Conflict**: If port 5000 is in use, modify the last line in `app.py`
3. **Dependencies**: Ensure all requirements are installed with `pip install -r requirements.txt`

## Enjoy!

Chat with Eli, your friendly AI assistant!
