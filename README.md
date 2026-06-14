# WarehouseIQ - Smart Operations Dashboard

A full-stack smart warehouse operations dashboard for inventory monitoring, order tracking, demand forecasting, backlog management, purchase orders, spending analytics, and operational reports.

![Dashboard](docs/dashboard-screenshot.png)

---

## Overview

WarehouseIQ is a full-stack operations intelligence system designed for warehouse and manufacturing environments. It helps users monitor inventory health, identify low-stock items, track order pipelines, analyze demand forecasts, review backlog items, manage purchase orders, and view spending insights from a centralized dashboard.

The application includes a modern Vue.js frontend and a FastAPI backend with REST API endpoints. The project uses in-memory mock data, so it can be run locally without setting up a database.

---

## Tech Stack

### Frontend

* Vue.js 3
* Vite
* JavaScript
* Vue Router
* Axios
* CSS

### Backend

* Python
* FastAPI
* Uvicorn
* Pydantic
* REST API

### Data

* In-memory mock data
* JSON/Python mock data structures
* No external database required

---

## Features

* Smart dashboard with key operational metrics
* Inventory tracking across multiple warehouses
* Low-stock inventory monitoring
* High-value inventory analysis
* Order management with status tracking
* Demand forecasting with trend analysis
* Backlog monitoring
* Purchase order management
* Spending analytics
* Monthly spending breakdown
* Category-wise cost analysis
* Quarterly performance reports
* Monthly order and revenue trends
* Task management
* API health monitoring
* Frontend API online/offline status indicator
* Responsive dashboard layout

---

## Project Structure

```text
warehouseiq-operations-dashboard/
│
├── client/
│   ├── src/
│   │   ├── components/
│   │   ├── composables/
│   │   ├── views/
│   │   ├── App.vue
│   │   └── api.js
│   ├── package.json
│   └── vite.config.js
│
├── server/
│   ├── main.py
│   ├── mock_data.py
│   └── requirements.txt
│
├── docs/
│   └── dashboard-screenshot.png
│
├── README.md
└── .gitignore
```

---

## API Endpoints

The backend runs on:

```text
http://localhost:8001
```

Swagger API documentation:

```text
http://localhost:8001/docs
```

### Main Backend Routes

| Method | Endpoint                      | Description                    |
| ------ | ----------------------------- | ------------------------------ |
| GET    | `/`                           | Root API status                |
| GET    | `/api/health`                 | Backend health check           |
| GET    | `/api/inventory`              | Get inventory items            |
| GET    | `/api/inventory/{item_id}`    | Get single inventory item      |
| GET    | `/api/inventory/low-stock`    | Get low-stock items            |
| GET    | `/api/inventory/analytics`    | Get inventory analytics        |
| GET    | `/api/inventory/high-value`   | Get high-value inventory items |
| GET    | `/api/orders`                 | Get orders                     |
| GET    | `/api/orders/{order_id}`      | Get single order               |
| GET    | `/api/orders/analytics`       | Get order analytics            |
| GET    | `/api/demand`                 | Get demand forecasts           |
| GET    | `/api/demand/analytics`       | Get demand analytics           |
| GET    | `/api/backlog`                | Get backlog items              |
| GET    | `/api/backlog/analytics`      | Get backlog analytics          |
| GET    | `/api/purchase-orders`        | Get purchase orders            |
| POST   | `/api/purchase-orders`        | Create purchase order          |
| GET    | `/api/dashboard/summary`      | Get dashboard summary          |
| GET    | `/api/spending/summary`       | Get spending summary           |
| GET    | `/api/spending/monthly`       | Get monthly spending           |
| GET    | `/api/spending/categories`    | Get category spending          |
| GET    | `/api/spending/transactions`  | Get spending transactions      |
| GET    | `/api/reports/quarterly`      | Get quarterly reports          |
| GET    | `/api/reports/monthly-trends` | Get monthly trends             |
| GET    | `/api/tasks`                  | Get task list                  |
| POST   | `/api/tasks`                  | Create task                    |
| DELETE | `/api/tasks/{task_id}`        | Delete task                    |
| PATCH  | `/api/tasks/{task_id}/toggle` | Toggle task status             |

---

## Local Setup

### Prerequisites

Install the following before running the project:

* Python 3.10 or higher
* Node.js LTS
* npm
* Git

---

## Run Backend

Open terminal in the project root folder:

```bash
cd server
```

Create virtual environment:

```bash
python -m venv .venv
```

Activate virtual environment on Windows:

```bash
.venv\Scripts\activate
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Run backend server:

```bash
python main.py
```

Backend will start at:

```text
http://localhost:8001
```

Check backend health:

```text
http://localhost:8001/api/health
```

---

## Run Frontend

Open a second terminal from the project root folder:

```bash
cd client
```

Install frontend dependencies:

```bash
npm install
```

Run frontend:

```bash
npm run dev
```

Frontend will start at:

```text
http://localhost:3000
```

Sometimes Vite may run on:

```text
http://localhost:5173
```

Use the URL shown in your terminal.

---

## Environment Variable

Create a `.env` file inside the `client` folder:

```env
VITE_API_BASE_URL=http://localhost:8001
```

After changing `.env`, restart the frontend server.

---

## API Health Status

The dashboard includes an API status badge.

When the backend is running, the frontend shows:

```text
API Online
```

When the backend is stopped or the wrong API URL is configured, it shows:

```text
API Offline
```

---

## Demo Data

The project uses mock operational data for:

* Inventory items
* Warehouse locations
* Order records
* Demand forecasts
* Backlog items
* Purchase orders
* Spending summaries
* Monthly spending
* Category spending
* Recent transactions
* Operational tasks

No database setup is required.

---

## Production Build

To create a production build of the frontend:

```bash
cd client
npm run build
```

Build output will be generated inside:

```text
client/dist/
```

---

## GitHub Push Commands

Use these commands to push the project to GitHub:

```bash
git init
git add .
git commit -m "Initial commit - WarehouseIQ operations dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/warehouseiq-operations-dashboard.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

---

## Resume Description

**WarehouseIQ - Smart Operations Dashboard | Vue.js, FastAPI, Python**

Developed a full-stack smart warehouse operations dashboard using Vue.js and FastAPI. Built REST APIs for inventory tracking, low-stock alerts, high-value inventory analysis, order analytics, demand forecasting, backlog monitoring, purchase orders, spending insights, reports, and task management. Integrated frontend and backend using Axios and added API health monitoring with a real-time online/offline status indicator.

---

## Future Improvements

* Add PostgreSQL database
* Add authentication and role-based access control
* Add Docker support
* Add deployment on cloud platforms
* Add automated backend tests
* Add report export as PDF or Excel
* Add real-time stock updates
* Add admin dashboard

---

## Project Status

This is a portfolio-ready full-stack project built using mock operational data. It demonstrates frontend development, backend API development, REST API integration, dashboard design, data filtering, and analytics-based reporting.

---

## Owner

Developed and maintained by **Pratibha**.
