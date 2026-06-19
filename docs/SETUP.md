# AgriSense Project Setup Guide

## Prerequisites

- Python 3.9+
- Node.js 16+
- PostgreSQL 12+
- MongoDB 5+
- Docker & Docker Compose (optional)
- Git

## Quick Start with Docker

### 1. Clone Repository
```bash
git clone <repository-url>
cd AgriSense
```

### 2. Configure Environment
```bash
cp config/.env.example config/.env
# Edit config/.env with your settings
```

### 3. Start Services
```bash
cd docker
docker-compose up -d
```

This will start:
- PostgreSQL (port 5432)
- MongoDB (port 27017)
- Redis (port 6379)
- MQTT Broker (port 1883)
- Django Backend (port 8000)
- Next.js Frontend (port 3000)
- Celery Worker

### 4. Access Applications
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/api
- Django Admin: http://localhost:8000/admin

## Manual Setup (Without Docker)

### Backend Setup

#### 1. Create Python Virtual Environment
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 3. Create .env File
```bash
cp ../config/.env.example .env
```

#### 4. Database Migration
```bash
python manage.py makemigrations
python manage.py migrate
```

#### 5. Create Superuser
```bash
python manage.py createsuperuser
```

#### 6. Start Development Server
```bash
python manage.py runserver
```

### Frontend Setup

#### 1. Install Dependencies
```bash
cd frontend
npm install
# or
yarn install
```

#### 2. Create .env.local File
```bash
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api" > .env.local
```

#### 3. Start Development Server
```bash
npm run dev
# or
yarn dev
```

Visit http://localhost:3000

## Database Setup

### PostgreSQL

Create database and user:
```sql
CREATE DATABASE agrisense_db;
CREATE USER agrisense_user WITH PASSWORD 'your_password';
ALTER ROLE agrisense_user SET client_encoding TO 'utf8';
ALTER ROLE agrisense_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE agrisense_user SET default_transaction_deferrable TO on;
ALTER ROLE agrisense_user SET default_transaction_read_committed TO off;
GRANT ALL PRIVILEGES ON DATABASE agrisense_db TO agrisense_user;
```

### MongoDB

Create database and user:
```bash
mongo
> use agrisense_sensors
> db.createUser({
    user: "agrisense_user",
    pwd: "your_password",
    roles: ["readWrite"]
  })
```

## Project Structure Overview

### Backend Structure
- `agrisense/` - Main Django project
  - `apps/` - Django applications for each module
    - `animal_health/` - Animal health monitoring
    - `feed_optimization/` - Feed management
    - `milk_production/` - Milk tracking
    - `breeding/` - Breeding management
    - `environment/` - Environmental monitoring
    - `financial/` - Financial management
    - `reporting/` - Analytics and reports
    - `users/` - User management
  - `ml_models/` - Machine learning models
  - `iot_service/` - IoT data ingestion
  - `utils/` - Shared utilities

### Frontend Structure
- `src/`
  - `components/` - React components for each module
  - `pages/` - Next.js pages
  - `styles/` - CSS/Tailwind styles
  - `utils/` - Utility functions
  - `hooks/` - Custom React hooks
  - `public/` - Static assets

## API Documentation

### Authentication
All endpoints require authentication. Use token-based authentication:

```bash
POST /api/auth/token/
{
  "username": "user",
  "password": "password"
}
```

Response:
```json
{
  "token": "your-auth-token"
}
```

Use token in headers:
```
Authorization: Token your-auth-token
```

### Available Endpoints

#### Animals
- `GET /api/animals/` - List all animals
- `POST /api/animals/` - Create new animal
- `GET /api/animals/{id}/` - Get animal details
- `PUT /api/animals/{id}/` - Update animal
- `DELETE /api/animals/{id}/` - Delete animal
- `GET /api/animals/{id}/health_status/` - Get health status

#### Health Metrics
- `GET /api/animals/metrics/` - List metrics
- `POST /api/animals/metrics/` - Create metric
- `GET /api/animals/metrics/{id}/` - Get metric details

#### Health Alerts
- `GET /api/animals/alerts/` - List alerts
- `POST /api/animals/alerts/{id}/acknowledge/` - Acknowledge alert
- `POST /api/animals/alerts/{id}/resolve/` - Resolve alert

## Development Tips

### Code Formatting
```bash
# Backend
black backend/
flake8 backend/

# Frontend
npm run lint
npm run format
```

### Running Tests
```bash
# Backend
cd backend
python manage.py test

# Frontend
cd frontend
npm test
```

### Creating Migrations
```bash
cd backend
python manage.py makemigrations
python manage.py migrate
```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port
lsof -i :8000  # On Unix
netstat -ano | findstr :8000  # On Windows

# Kill process (replace PID)
kill -9 <PID>  # On Unix
taskkill /PID <PID> /F  # On Windows
```

### Database Connection Issues
- Verify PostgreSQL is running
- Check credentials in .env
- Ensure database exists

### Redis Connection Issues
- Start Redis server
- Check Redis connection: `redis-cli ping`

## Deployment

See [DEPLOYMENT.md](../DEPLOYMENT.md) for cloud deployment instructions.

## Support

For issues and questions:
- Check documentation in `/docs`
- Review API documentation
- Check logs in `/backend/logs`

## License

This project is proprietary software for Sameer's Dairy and Meadows.
