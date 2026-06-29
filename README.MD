# Travel Planner API

A RESTful CRUD application built with Django and Django REST Framework to manage travel projects and desired places to visit. The system integrates with the Art Institute of Chicago API to validate places.

## Prerequisites
- Docker and Docker Compose

## Setup and Run Instructions

The application is containerized and includes both the Django backend and a Redis instance for caching.

1. Clone the repository to your local machine.

2. Create a `.env` file in the root directory and set the Redis host so the backend can connect to the Docker container and set admin user data:
   ```env
    REDIS_HOST=redis
    DJANGO_SUPERUSER_USERNAME=admin
    DJANGO_SUPERUSER_PASSWORD=admin
    DJANGO_SUPERUSER_EMAIL=admin@gmail.com
   ```

3. Build and start the containers:
   ```bash
   docker-compose -f docker-compose.dev.yml up --build
   ```
   
4. The API will be available at: `http://localhost:8000/api/`

*(Note: The docker-compose setup automatically runs database migrations and uses a SQLite database).*

## Postman Collection

A complete Postman collection covering all endpoints, validations, and edge cases is included in the repository. 

**Location:** `docs/travel-planner.postman_collection.json`

To use it:
1. Import the file into Postman.
2. Set the `BACKEND_API` collection variable to `http://localhost:8000/api`.

## Implemented Features & Bonus Points

**Core Validations:**
- Ensured a project contains between 1 and 10 places.

- Validated that `external_id` exists in the Art Institute of Chicago API before saving.

- Prevented adding the same external place to the same project more than once (`UniqueConstraint`).

- Prevented deletion of a project if any of its places are marked as visited.

- Handled parallel requests and database race conditions using `transaction.atomic()` and `select_for_update()`.

**Bonus Points:**
- **Docker:** Configured `Dockerfile.dev` and `docker-compose.dev.yml`.

- **Postman Collection:** Provided in the `docs` directory.

- **Extended Business Logic (Pagination & Filtering):** Implemented pagination and filtering using `django-filter` (e.g., `GET /api/project-places/?project=1` or `GET /api/projects/?is_completed=true`).

- **Caching:** Caching responses from the third-party API using Redis (each ID is cached independently with a TTL).

- **Code Quality:** Business logic is separated from views into a dedicated `services.py` layer. Custom exceptions are used for error handling.