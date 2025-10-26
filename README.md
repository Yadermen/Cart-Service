The **Constructor** project consists of the following microservices:

- **Users Service** (Django + DRF):
  - Main API for user management, authentication, and administration.
  - Admin Panel: [http://localhost:8000/admin](http://localhost:8000/admin)
  - Swagger UI: [http://localhost:8000/swagger/](http://localhost:8000/swagger/)
  - Redoc: [http://localhost:8000/redoc/](http://localhost:8000/redoc/)

- **Cart Service** (FastAPI):
  - API for managing user shopping carts.
  - Admin Panel (sqladmin): [http://localhost:9001/admin](http://localhost:9001/admin)
  - Swagger UI: [http://localhost:9001/docs](http://localhost:9001/docs)
  - Redoc: [http://localhost:9001/redoc](http://localhost:9001/redoc)

- **Favorites Service** (FastAPI):
  - API for managing favorite products.
  - Admin Panel (sqladmin): [http://localhost:9002/admin](http://localhost:9002/admin)
  - Swagger UI: [http://localhost:9002/docs](http://localhost:9002/docs)
  - Redoc: [http://localhost:9002/redoc](http://localhost:9002/redoc)

- **Products Service** (FastAPI):
  - API for managing products.
  - Admin Panel (sqladmin): [http://localhost:9003/admin](http://localhost:9003/admin)
  - Swagger UI: [http://localhost:9003/docs](http://localhost:9003/docs)
  - Redoc: [http://localhost:9003/redoc](http://localhost:9003/redoc)


## Installation and Startup Order

1. **Prepare your environment**
   - Make sure you have [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/) installed on Windows.
   - Clone the repository and navigate to the project root directory.

2. **Configure Environment Variables**
   - The project includes an original `.env` file with out-of-the-box secrets. If necessary, generate new values for DJANGO_SECRET_KEY and JWT_SECRET_KEY.
   - Note: For proper JWT token functionality, DJANGO_SECRET_KEY and JWT_SECRET_KEY must be identical.

3. **Running the Project using Docker Compose**
   - Open a terminal in the project root directory.
   - Run the following command:
     ```
     docker-compose up --build
     ```

4. **Stopping and Removing Running Containers**
   - Open a terminal in the project root directory.
   - Run the following command:
     ```
     docker-compose down
     ```