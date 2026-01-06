# 💰 FastFinance - Full Stack Financial Dashboard

FastFinance is a modern, containerized personal finance management application designed to track incomes, expenses, and account balances with real-time analytics.

Built with a **Microservices-ready architecture**, it ensures financial data integrity through ACID-compliant transactions and features a secure JWT-based authentication system.


## 🚀 Key Features

* **📊 Interactive Dashboard:** Real-time KPI metrics (Net Worth, Cash Flow) and interactive charts using Plotly.
* **🔐 Secure Authentication:** User registration and login system secured with **JWT (JSON Web Tokens)** and Argon2 password hashing.
* **💸 Smart Expense Management:**
    * **CRUD Operations:** Create, Read, Update, and Delete expenses.
    * **Financial Consistency Logic:** Automatically refunds the amount to the wallet when an expense is deleted, ensuring the account balance is always accurate.
* **🐳 Fully Containerized:** One-command setup using **Docker** and **Docker Compose**.
* **⚡ Async Database:** High-performance database operations using **SQLAlchemy Async** and **PostgreSQL**.
* **🎨 Modern UI:** Built with **Streamlit** for a responsive and dark-mode enabled frontend experience.

## 🛠️ Tech Stack

* **Backend:** Python 3.12, FastAPI, Pydantic (v2)
* **Frontend:** Streamlit, Plotly Express
* **Database:** PostgreSQL 15, SQLAlchemy (Async), Alembic (Migrations)
* **DevOps:** Docker, Docker Compose
* **Security:** Python-Jose (JWT), Passlib (Argon2)


## ⚡ Quick Start (Run in 2 Minutes)

Run these 5 commands in your terminal to get started immediately:

```bash
# 1. Clone the repository
git clone [https://github.com/Nebi191/fast-finance-app.git](https://github.com/Nebi191/fast-finance-app.git)
cd fast-finance-app

# 2. Create the environment file
# (Windows users: manually copy .env.example contents to a new .env file)
cp .env.example .env

# 3. Start the application with Docker
docker-compose up -d --build

# 4. Create database tables (Migrations)
docker-compose exec backend alembic upgrade head
That's it! 🚀

Frontend: http://localhost:8501

Backend API: http://localhost:8000/docs
