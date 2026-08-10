# FastAPI E-Commerce

A full-stack e-commerce application with a **FastAPI + PostgreSQL** backend and a plain **HTML/CSS/JavaScript** frontend. It supports user authentication, product & category browsing, a shopping cart, order placement, and an admin panel for managing products, categories, orders, and users.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Database Schema (Overview)](#database-schema-overview)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [1. Clone the repository](#1-clone-the-repository)
  - [2. Create a virtual environment](#2-create-a-virtual-environment)
  - [3. Install dependencies](#3-install-dependencies)
  - [4. Configure environment variables](#4-configure-environment-variables)
  - [5. Set up the database](#5-set-up-the-database)
  - [6. Run the backend server](#6-run-the-backend-server)
  - [7. Run the frontend](#7-run-the-frontend)
- [API Overview](#api-overview)
- [Authentication & Roles](#authentication--roles)
- [File Uploads](#file-uploads)
- [Deployment Notes](#deployment-notes)
- [Security Checklist Before Going Live](#security-checklist-before-going-live)
- [Troubleshooting](#troubleshooting)

---

## Features

**Customer-facing**
- User registration & login (JWT-based authentication)
- Browse products with search, category filter, and pagination
- View product details and images
- Add/update/remove items in a personal shopping cart
- Place orders from the cart and view order history

**Admin-facing**
- Dashboard with basic store statistics
- Manage categories (create/list/delete)
- Manage products (create/update/delete, upload product images)
- View and update order statuses (pending → paid → shipped → delivered / cancelled)
- Manage/view users

---

## Tech Stack

| Layer          | Technology                                              |
|----------------|----------------------------------------------------------|
| Backend        | [FastAPI](https://fastapi.tiangolo.com/) (Python)         |
| Database       | PostgreSQL                                                |
| ORM            | SQLAlchemy 2.0 (typed `Mapped` models)                    |
| Auth           | JWT (`python-jose`) + password hashing (`passlib[bcrypt]`)|
| Server         | Uvicorn                                                   |
| Validation     | Pydantic v2 / `pydantic-settings`                         |
| Frontend       | Static HTML, CSS, vanilla JavaScript (calls the API)      |

---

## Project Structure

```
fastapi ecommerce/
├── app/
│   ├── main.py              # FastAPI app instance, middleware, router registration
│   ├── config.py            # Settings loaded from .env (pydantic-settings)
│   ├── database.py          # SQLAlchemy engine & session setup
│   ├── dependencies.py      # get_db, get_current_user, get_current_admin
│   ├── security.py          # Password hashing & JWT creation/decoding
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── utils.py             # Helper functions (e.g. saving uploaded images)
│   ├── models/               # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── category.py
│   │   ├── product.py
│   │   ├── product_image.py
│   │   ├── cart.py
│   │   ├── cart_item.py
│   │   ├── order.py
│   │   └── order_item.py
│   └── router/                # API route handlers, grouped by resource
│       ├── auth.py           # /auth (register, login)
│       ├── users.py          # /users (profile, admin user list)
│       ├── categories.py     # /categories
│       ├── products.py       # /products (incl. image upload)
│       ├── cart.py           # /cart
│       ├── orders.py         # /orders
│       └── admin.py          # /admin (stats, all orders)
├── frontend/
│   ├── index.html            # Storefront home page
│   ├── products.html         # Product listing
│   ├── product-detail.html   # Single product page
│   ├── categories.html       # Category listing
│   ├── cart.html              # Shopping cart
│   ├── orders.html            # Customer order history
│   ├── login.html / register.html
│   ├── admin-dashboard.html
│   ├── admin-products.html
│   ├── admin-categories.html
│   ├── admin-orders.html
│   ├── admin-users.html
│   ├── CSS/style.css
│   └── js/
│       ├── api.js             # Wrapper around fetch() calls to the backend API
│       └── nav.js             # Shared navigation logic
├── uploads/
│   └── products/              # Uploaded product images are stored here (served at /uploads)
├── requirements.txt
└── .env                       # Environment configuration (NOT committed — see below)
```

> **Note:** The uploaded project also contained a local Python virtual environment folder (`ecommerce/`) and `app/__pycache__`. These are build artifacts, not source code — they should **not** be pushed to the cloud (see [Deployment Notes](#deployment-notes)).

---

## Database Schema (Overview)

| Table              | Purpose                                                             |
|--------------------|----------------------------------------------------------------------|
| `users`            | Customer & admin accounts (`is_admin`, `is_active` flags)            |
| `categories`       | Product categories                                                  |
| `products`         | Product catalog (price, stock, active flag)                         |
| `product_category` | Many-to-many join table between products and categories             |
| `product_images`   | Images belonging to a product (with a primary-image flag)            |
| `carts`            | One cart per user                                                    |
| `cart_items`       | Line items inside a cart                                             |
| `orders`           | Placed orders (status, total, shipping address)                     |
| `order_items`      | Line items inside an order, capturing price at time of purchase      |

Tables are created automatically on startup via `Base.metadata.create_all(bind=engine)` in `main.py` — there is no separate migration tool (e.g. Alembic) configured in this project.

---

## Getting Started

### Prerequisites

- Python 3.11+ (the bundled venv shows Python 3.14, but any modern 3.11+ should work)
- PostgreSQL 13+ running locally or accessible remotely
- `pip` for installing dependencies

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd "fastapi ecommerce"
```

### 2. Create a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root (same folder as `requirements.txt`) with the following keys:

```env
DATABASE_URL=postgresql://<db_user>:<db_password>@<db_host>:5432/<db_name>
SECRET_KEY=<a-long-random-secret-string>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
UPLOAD_DIR=uploads/products
```

- `DATABASE_URL` — your PostgreSQL connection string.
- `SECRET_KEY` — used to sign JWTs. Generate one with, e.g., `python -c "import secrets; print(secrets.token_hex(32))"`.
- `UPLOAD_DIR` — local folder where product images are stored.

**Do not commit your real `.env` file.** Commit a `.env.example` with placeholder values instead, and add `.env` to `.gitignore`.

### 5. Set up the database

Create the target database in PostgreSQL (matching the name in `DATABASE_URL`):

```sql
CREATE DATABASE data_db;
```

The application creates all tables automatically the first time it starts (no manual migration step needed).

### 6. Run the backend server

From the project root (the folder containing the `app/` package):

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

- Interactive API docs (Swagger UI): `http://127.0.0.1:8000/docs`
- Alternative docs (ReDoc): `http://127.0.0.1:8000/redoc`

### 7. Run the frontend

The `frontend/` folder is static HTML/CSS/JS and calls the backend via `js/api.js`. You can serve it with any static file server, for example:

```bash
cd frontend
python -m http.server 5500
```

Then open `http://127.0.0.1:5500` in your browser. Make sure `js/api.js` points at the correct backend base URL (update it if your backend isn't running on `http://127.0.0.1:8000`).

---

## API Overview

All endpoints are documented interactively at `/docs`. Summary by resource:

| Resource      | Prefix       | Endpoints |
|---------------|--------------|-----------|
| Auth          | `/auth`      | `POST /register`, `POST /login` |
| Users         | `/users`     | `GET /me`, `PUT /me`, `GET /` (admin), `PUT /{user_id}` (admin) |
| Categories    | `/categories`| `GET /`, `GET /{id}`, `POST /` (admin), `DELETE /{id}` (admin) |
| Products      | `/products`  | `GET /` (search, category filter, pagination), `GET /{id}`, `POST /` (admin), `PUT /{id}` (admin), `DELETE /{id}` (admin), `POST /{id}/images` (admin), `DELETE /{id}/images/{image_id}` (admin) |
| Cart          | `/cart`      | `GET /`, `POST /items`, `PUT /items/{item_id}`, `DELETE /items/{item_id}`, `DELETE /` (clear cart) |
| Orders        | `/orders`    | `POST /` (create from cart), `GET /` (my orders), `GET /{id}`, `PUT /{id}/status` (admin) |
| Admin         | `/admin`     | `GET /stats`, `GET /orders` (all orders) |

Product listing (`GET /products`) supports query parameters: `search`, `category_id`, `skip`, `limit`.

---

## Authentication & Roles

- Authentication uses **OAuth2 password flow + JWT bearer tokens**. Log in via `POST /auth/login` to receive an access token, then send it as `Authorization: Bearer <token>` on subsequent requests.
- Passwords are hashed with **bcrypt** before being stored; plaintext passwords are never saved.
- Two roles exist, controlled by the `is_admin` flag on the `users` table:
  - **Regular users** can manage their own profile, cart, and orders.
  - **Admins** can additionally manage categories, products, product images, all orders, and users.
- There is no self-service way to become an admin — the first admin account should be promoted directly in the database (e.g. `UPDATE users SET is_admin = true WHERE email = '...'`).

---

## File Uploads

- Product images are uploaded via `POST /products/{product_id}/images` and stored on disk under the folder configured by `UPLOAD_DIR` (default `uploads/products`).
- Uploaded files are served back as static files at the `/uploads` path (mounted in `main.py`).
- When deploying to the cloud, keep in mind that most platforms (e.g. containers, serverless, ephemeral disks) do **not** persist local file storage between deploys/restarts — consider moving to a persistent volume or an object store (e.g. S3-compatible storage) for production use.

---

## Deployment Notes

Before pushing this project to a cloud repository or hosting platform:

1. **Remove local build artifacts.** The uploaded project contains a full local virtual environment folder (`ecommerce/`) and `app/__pycache__`. Delete these and instead commit a `.gitignore` containing at least:
   ```
   venv/
   ecommerce/
   __pycache__/
   *.pyc
   .env
   uploads/
   ```
2. **Never commit `.env` with real secrets.** Provide a `.env.example` template (see [step 4](#4-configure-environment-variables)) and load real values via your hosting platform's secret/environment variable manager.
3. **Rotate the `SECRET_KEY`** and database credentials before going live — do not reuse any values that were used during local development.
4. **CORS** is currently configured to allow all origins (`allow_origins=["*"]`) in `main.py`. Restrict this to your actual frontend domain(s) in production.
5. **Database migrations:** since tables are created via `create_all` rather than a migration tool, consider introducing Alembic if you expect the schema to evolve after the first deployment.
6. **Static file storage:** see [File Uploads](#file-uploads) above regarding persistent storage for uploaded images.

---

## Security Checklist Before Going Live

- [ ] Replace the default `SECRET_KEY` with a securely generated value
- [ ] Use a strong, unique database password (not the development one)
- [ ] Restrict CORS `allow_origins` to known frontend domain(s)
- [ ] Serve the API over HTTPS
- [ ] Ensure `.env` and virtual environment folders are excluded via `.gitignore`
- [ ] Set up a persistent/object storage solution for uploaded images
- [ ] Add rate limiting / request validation as needed for public exposure

---

## Troubleshooting

- **"Could not validate credentials" (401):** Your access token is missing, expired, or invalid — log in again via `/auth/login`.
- **Database connection errors:** Double-check `DATABASE_URL` in `.env` and confirm PostgreSQL is running and reachable.
- **Uploaded images not showing:** Confirm `UPLOAD_DIR` exists and that the frontend is pointing to the correct backend URL for the `/uploads` static path.
- **CORS errors in the browser:** Confirm the backend is running and that `allow_origins` in `main.py` includes your frontend's origin.
