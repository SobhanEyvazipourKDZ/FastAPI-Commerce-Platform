# FastAPI Commerce Platform

An asynchronous e-commerce backend built with **FastAPI**, **SQLAlchemy 2.0**, and **PostgreSQL**. This project provides the core functionality of an online shopping platform, including user authentication, product catalog management, shopping cart operations, order processing, and online payments.

The application follows a layered architecture to keep business logic, API endpoints, and database operations organized and maintainable.

## Features

- **Authentication & Authorization:** JWT-based authentication with access and refresh tokens.
- **Product Catalog:** Browse, search, and manage products and categories.
- **Shopping Cart:** Add, update, and remove products from the cart.
- **Order Management:** Create orders and manage the checkout process.
- **Payment Integration:** Stripe PaymentIntents and webhook handling.
- **Product Reviews:** Submit, update, and manage product reviews.
- **Asynchronous Operations:** Async database queries and non-blocking operations.
- **Background Tasks:** Celery workers for handling background jobs.
- **Rate Limiting:** Redis-based request rate limiting.
- **API Documentation:** Interactive API documentation with Swagger UI and ReDoc.
- **Containerization:** Docker and Docker Compose for development and deployment.

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Backend Framework | FastAPI |
| ORM | SQLAlchemy 2.0 |
| Database | PostgreSQL |
| Database Migrations | Alembic |
| Data Validation | Pydantic |
| Authentication | JWT |
| Payment Gateway | Stripe |
| Caching & Rate Limiting | Redis |
| Background Tasks | Celery |
| Containerization | Docker, Docker Compose |
| Testing | Pytest |

## Project Structure

```text
fastapi-commerce-platform/
│
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   ├── repositories/
│   ├── services/
│   ├── tasks/
│   ├── utils/
│   └── main.py
│
├── alembic/
├── scripts/
├── tests/
│
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Architecture

The application uses a layered architecture to separate different responsibilities:

```text
Client Request
      |
      v
 API Router
      |
      v
   Service
      |
      v
 Repository
      |
      v
  Database
```

- **API Layer:** Handles HTTP requests, responses, and routing.
- **Service Layer:** Contains application logic and business rules.
- **Repository Layer:** Manages database queries and data persistence.
- **Models & Schemas:** Define database entities and request/response structures.

## Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.10+
- Docker and Docker Compose
- Git

### Installation

1. Clone the repository:

```bash
git clone https://github.com/SobhanEyvazipourKDZ/fastapi-commerce-platform.git

cd fastapi-commerce-platform
```

2. Create the environment file:

**Linux / macOS / Git Bash:**

```bash
cp .env.example .env
```

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

3. Configure the environment variables in `.env`, including database credentials, JWT secret, Redis connection, and Stripe API keys.

### Run with Docker

Build and start the application:

```bash
docker compose up --build
```

### Run Locally

Create and activate a virtual environment:

```bash
python -m venv .venv
```

**Windows:**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run database migrations:

```bash
alembic upgrade head
```

Start the FastAPI application:

```bash
uvicorn app.main:app --reload
```

## API Documentation

After starting the application, the API documentation is available at:

| Documentation | URL |
|---|---|
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

## API Modules

The API provides endpoints for the following modules:

| Module | Description |
|---|---|
| Authentication | User registration, login, and token management |
| Users | User profile management |
| Products | Product creation, listing, and management |
| Categories | Product category management |
| Cart | Shopping cart operations |
| Orders | Checkout and order management |
| Payments | Stripe payment processing and webhooks |
| Reviews | Product ratings and reviews |

## Background Processing

Celery is used to execute time-consuming operations outside the main request-response cycle.

Redis is used as the message broker and supports background task processing.

## Testing

Run the test suite using:

```bash
pytest
```

## Author

**Sobhan Eyvazipour**

- GitHub: [@SobhanEyvazipourKDZ](https://github.com/SobhanEyvazipourKDZ)

---

Developed as a backend development project to explore asynchronous Python development, REST API design, database management, authentication, payment integration, and background task processing.
