# Finance Dashboard API

A secure, modular, and high-performance finance data processing API using Django and Django REST Framework. This project focuses on implementing strict Role-Based Access Control (RBAC), utilizing highly efficient database aggregation techniques, and adhering to strict clean code practices.

## Tech Stack

- **Framework:** Django & Django REST Framework (DRF)
- **Authentication:** JWT (JSON Web Tokens) via SimpleJWT
- **Database:** SQLite (easily swappable to PostgreSQL)

## Local Setup Instructions

1. **Create and Activate a Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

2. **Install Requirements**
   ```bash
   pip install -r requirements.txt
   ```

3. **Apply Database Migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Create a Superuser**
   ```bash
   python manage.py createsuperuser
   ```

5. **Start the Development Server**
   ```bash
   python manage.py runserver
   ```

> **IMPORTANT**: By default, our custom user model creates accounts with the `Viewer` role. To perform POST/PUT actions, you must log into the Django Admin dashboard (`http://127.0.0.1:8000/admin/`) and explicitly change your superuser's role to **`Admin`**.

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/admin/` | GET, POST | Django Admin Dashboard. |
| `/api/token/` | POST | Obtain a JWT access and refresh token pair. |
| `/api/token/refresh/` | POST | Submit a refresh token to get a new access token. |
| `/api/finance/records/` | GET | List finance records (Requires *Admin* or *Analyst*). |
| `/api/finance/records/` | POST | Create a new finance record (Requires *Admin*). |
| `/api/finance/records/<id>/` | GET, PUT, PATCH, DELETE | Retrieve, modify, or delete a specific record. |
| `/api/finance/records/dashboard_summary/` | GET | Aggregated JSON with total income, expenses, category data, and monthly trends. |
| `/api/users/` | GET, POST | Manage users (Requires *Admin*). |
| `/api/schema/` | GET | Raw OpenAPI schema for the API. |
| `/api/docs/` | GET | **Interactive Swagger UI** documentation for testing all endpoints. |

## Architecture & Design Decisions

We purposefully built this backend using **Django and DRF** for rapid, secure API development driven by battle-tested conventions. Operating on top of DRF, we implemented **custom DRF Permission classes** to administer strict Role-Based Access Control (RBAC), firmly decoupling security validation from application logic. Additionally, to guarantee performance at scale, we completely avoided sluggish, in-memory Python loops within the `dashboard_summary` view; instead, we routed computations directly to the database via **Django ORM's `aggregate` and `annotate`** functions. While **SQLite** is utilized here for simplicity and to honor assessment constraints, our adherence to Django's native ORM mappings allows for effortless migration to a robust data engine like PostgreSQL when deploying to production.
