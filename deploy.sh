#!/bin/bash

# 🚀 Chat App Deployment Script
# This script helps prepare your Django chat app for deployment

echo "🚀 Preparing Chat App for Deployment..."

# Check if we're in the right directory
if [ ! -f "manage.py" ]; then
    echo "❌ Error: manage.py not found. Please run this script from the project root."
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file..."
    cat > .env << EOF
# Production Environment Variables
SECRET_KEY=$(python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=chat_app
DB_USER=postgres
DB_PASSWORD=your_password_here
DB_HOST=localhost
DB_PORT=5432
EOF
    echo "✅ .env file created with generated SECRET_KEY"
    echo "⚠️  Please update the database credentials in .env file"
else
    echo "✅ .env file already exists"
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo "🗄️  Running database migrations..."
python manage.py migrate

# Collect static files
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput

# Create superuser if needed
echo "👤 Do you want to create a superuser? (y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    python manage.py createsuperuser
fi

echo "✅ Deployment preparation complete!"
echo ""
echo "🎯 Next steps:"
echo "1. Update your .env file with production credentials"
echo "2. Choose a hosting platform (Railway, Render, Heroku)"
echo "3. Follow the instructions in DEPLOYMENT.md"
echo "4. Set environment variables on your hosting platform"
echo "5. Deploy your app!"
echo ""
echo "📚 For detailed instructions, see DEPLOYMENT.md"
