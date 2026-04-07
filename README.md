# Real-Time Chat Application (Django + Channels)

A portfolio-ready full-stack chat application with room-based WebSocket messaging, message persistence, responsive UI, typing indicator, and connected user count.

## Features

- Django + Channels WebSocket backend
- Room-based chat (`/ws/chat/<room_name>/`)
- Real-time broadcast to all users in a room
- SQLite message persistence
- Input validation (empty message blocked)
- Connected users counter per room
- Typing indicator
- Responsive modern UI with fade-in message animation

## Project Structure

- `backend/` - Django + Channels backend
- `frontend/templates/index.html` - Chat page
- `frontend/static/styles.css` - UI styling
- `frontend/static/app.js` - WebSocket client logic

## Quick Start

1. Create and activate virtual environment:

   - Windows PowerShell:
     - `python -m venv .venv`
     - `.\.venv\Scripts\Activate.ps1`

2. Install dependencies:

   - `pip install -r requirements.txt`

3. Run migrations:

   - `cd backend`
   - `python manage.py makemigrations`
   - `python manage.py migrate`

4. Start the server:

   - `python manage.py runserver`

5. Open app:

   - Browser: `http://127.0.0.1:8000/`

6. Test real-time behavior:

   - Open two browser tabs/windows
   - Use different usernames
   - Join same room (e.g., `general`) and chat

## WebSocket URL

Default room example:

- `ws://127.0.0.1:8000/ws/chat/general/`

