# ChatApp

A real-time chat application built with Django and Django Channels.

## Features

- Real-time messaging using WebSockets
- User authentication
- Public and private chat rooms
- Room invitations
- Member management
- Modern, responsive UI
- Message history

## Tech Stack

- Django 5.2.5
- Django Channels 4.3.1
- Bootstrap 5
- SQLite (development)
- WebSocket support

## Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/chatapp.git
cd chatapp
```

2. Create a virtual environment and activate it:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create a superuser (admin):
```bash
python manage.py createsuperuser
```

6. Run the development server:
```bash
python manage.py runserver
```

Visit http://127.0.0.1:8000/ to see the application.

## Development

- The main chat application is in the `chat` directory
- Templates are in the `templates` directory
- Static files are in the `static` directory

## Deployment

See `DEPLOYMENT.md` for detailed deployment instructions on various platforms.

## License

MIT License - feel free to use this project for your own purposes.