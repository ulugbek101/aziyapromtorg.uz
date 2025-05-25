# Industrial Equipment Delivery and Installation

This project is a Django-based web application for managing the delivery and installation of industrial equipment. It includes features for tracking orders, scheduling installations, and managing customer information.

Requirements:
- Python (>=3.8)
- PostgreSQL (or any preferred database)
- Virtual environment (venv)
- Django and required dependencies (listed in requirements.txt)

## Installation and Setup

Follow the steps below to set up the project on Windows, macOS, and Linux.


### 1. Clone the Repository
```bash
git clone https://github.com/your-repo/your-project.git
cd your-project
```

### 2. Create a Virtual Environment
Windows (PowerShell)
```bash
python -m venv .venv
```
MacOS / Linux (Bash)
```bash
python3 -m venv .venv
```

### 3. Activate the Virtual Environment
Windows (PowerShell)
```bash
.\venv\Scripts\Activate
```
MacOS / Linux (Bash)
```bash
source venv/bin/activate
```

### 4. Install Requirements
```bash
pip install requirements.txt
```

### 5. Create a .env File
Windows (PowerShell)
```bash
New-Item -Path .env -ItemType File
Add-Content .env "DEBUG=True"
Add-Content .env "DJANGO_SECRET_KEY=your-secret-key"
Add-Content .env "DB_NAME=your-database-name"
Add-Content .env "DB_PASSWORD=your-database-password"
Add-Content .env "ALLOWED_HOSTS=127.0.0.1,localhost"
```
MacOS / Linux (Bash)
```bash
touch .env
echo "DEBUG=True" >> .env
echo "DJANGO_SECRET_KEY=your-secret-key" >> .env
echo "DB_NAME=your-database-name" >> .env
echo "DB_PASSWORD=your-database-password" >> .env
echo "ALLOWED_HOSTS=127.0.0.1,localhost" >> .env
```

### 6. Apply Migrations
```bash
python manage.py migrate
```

### 7. Create a Superuser
```bash
python manage.py createsuperuser
```

### 8. Run the Development Server
```bash
python manage.py runserver 0.0.0.0:8000
```

### 9. Access the Application
Open your browser and navigate to:
```bash
http://127.0.0.1:8000/
```


### Environment Variables
Make sure to set up the following environment variables in your .env file:
```text
# Django
DJANGO_SECRET_KEY=YOUR_SECRET_KEY
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# Database
DB_NAME=YOUR_DATABASE_NAME
DB_USER=YOUR_DATABASE_USER
DB_PASSWORD=YOUR_DATABASE_PASSWORD
DB_HOST=YOUR_DATABASE_HOST
DB_PORT=YOUR_DATABASE_PORT
```


### Additional Notes
- Ensure that PostgreSQL (or your chosen database) is running and properly configured.
- If using a different database, update the DATABASES setting in settings.py.
- For production deployment, make sure DEBUG=False and set appropriate security settings.

