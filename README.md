# AQI Monitoring Web Application

## Project Title
**Air Quality Index (AQI) Monitoring Web Application with User Authentication**

## Objective
To develop a fully functional, visually appealing, and responsive web application that allows users to register, log in, and utilize a dashboard to fetch real-time Air Quality Index (AQI) data for cities worldwide. This project demonstrates full-stack development capabilities using Flask (Python), SQLite, and modern frontend technologies.

---

## 1. System Architecture

The application follows a **Client-Server Architecture**:

-   **Client (Browser)**: The frontend is built with HTML5, CSS3, and Vanilla JavaScript. It handles user interactions, renders the UI, and communicates with the backend via HTTP requests. It is fully responsive and optimized for mobile and desktop.
-   **Backend Server (Flask)**: A Python Flask application serves as the core controller. It manages routing, business logic, session management, and proxies requests to the external AQI API to avoid exposing keys and to handle CORS/security.
-   **Database (SQLite)**: A lightweight, file-based relational database is used to store user credentials securely. It is ideal for development and easily scalable to MySQL/PostgreSQL.
-   **External AQI API**: The system consumes data from the World Air Quality Index (WAQI) API to provide real-time environmental data.

### Folder Structure
```
AQI_Project/
├── app.py              # Main application entry point (Server)
├── .env                # Environment variables (Secrets)
├── requirements.txt    # Python dependencies
├── setup.bat           # Windows setup script
├── aqi_app.db          # SQLite Database (Auto-created)
├── static/             # Static assets
│   ├── css/
│   │   └── style.css   # Main stylesheet (Modern UI)
│   └── js/
│       └── script.js   # Frontend logic & API handling
└── templates/          # HTML Templates (Jinja2)
    ├── base.html       # Base layout (Navbar, Footer)
    ├── index.html      # Landing page
    ├── login.html      # Login form
    ├── register.html   # Registration form
    └── dashboard.html  # Main AQI dashboard
```

---

## 2. Database Design

We use a relational database model. Currently implemented in SQLite.

### **Table: `users`**
| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Unique identifier for each user. |
| `username` | TEXT (Unique) | User's login handle. |
| `password` | TEXT | **Hashed** password string. |
| `created_at` | TIMESTAMP | Account creation time. |

**Security Note**: Passwords are **never** stored in plain text. We use `Werkzeug`'s `generate_password_hash` (PBKDF2+SHA256) to hash passwords before storage. This ensures that even if the database is compromised, user passwords remain secure.

---

## 3. Authentication System & 7. Backend Persistence

-   **Registration**: Users can create an account. The system checks for existing usernames to prevent duplicates.
-   **Login**: Users authenticate with their credentials. On success, a server-side **Session** is created.
-   **Sessions**: Flask's `session` object is used. It stores a signed cookie on the client browser. When the user returns, the server validates the cookie signature using the `SECRET_KEY` to restore the user's state (Logged In).
-   **Protection**: Routes like `/dashboard` are protected. If a non-authenticated user tries to access them, they are redirected to the login page.

---

## 4. AQI Data Module

The application uses an internal API endpoint (`/api/aqi`) which acts as a proxy:
1.  User enters a city in the Dashboard.
2.  Frontend (`script.js`) sends an async (AJAX) request to `/api/aqi?city=...`.
3.  Backend (`app.py`) receives the request, appends the API Key, and calls the external WAQI API.
4.  Backend processes the JSON response, extracts relevant data (AQI, Category, Suggestion), and sends a clean JSON response back to the frontend.
5.  Frontend updates the UI dynamically without reloading the page.

---

## 5. UI / UX Design & 6. Mobile Responsiveness

-   **Aesthetics**: The design features a "Dark Mode" premium integrated look with glassmorphism effects, smooth gradients, and FontAwesome icons.
-   **Interactivity**: Hover effects on buttons and cards, smooth page transitions, and a loading spinner provide immediate feedback.
-   **Responsiveness**: CSS Grid and Flexbox are used. Media queries (`@media`) ensure the layout adapts to mobile screens (stacking elements, resizing text) for a seamless experience on any device.

---

## 10. Setup & Execution Guide

### Prerequisites
-   Python 3.x installed and added to PATH.

### Quick Start (Windows)
1.  Double-click **`setup.bat`**. This script will automatically:
    -   Create a virtual environment (`venv`).
    -   Install all dependencies from `requirements.txt`.
2.  Run the application:
    ```bash
    python app.py
    ```
3.  Open your browser and navigate to: `http://127.0.0.1:5000`

### Manual Setup
```bash
# Create virtual environment
python -m venv venv

# Activate venv (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run App
python app.py
```

---

## 8. Deployment & Public Access

To deploy this request-response application to the cloud (e.g., Render, Railway):

1.  **Version Control**: Push code to GitHub.
2.  **Platform**: Sign up for **Render** (render.com).
3.  **New Web Service**: Connect your GitHub repo.
4.  **Settings**:
    -   Build Command: `pip install -r requirements.txt`
    -   Start Command: `gunicorn app:app` (You may need to add `gunicorn` to requirements.txt for production).
5.  **Environment Variables**: Add `SECRET_KEY` and `AQI_API_KEY` in the Render dashboard.
6.  **Deploy**: Render will generate a unique public URL (e.g., `https://aqi-monitor-xyz.onrender.com`).

---

## 9. Security Best Practices used

-   **Environment Variables**: Secrets are loaded from `.env` and not hardcoded.
-   **SQL Injection Prevention**: We use parameterized queries (`?` placeholders) in all SQLite executions.
-   **XSS Protection**: Jinja2 templates automatically escape variables to prevent Cross-Site Scripting.
-   **CSRF**: Start sessions with complex secret keys.

---

## 11. Scalability & Future Enhancements

-   **Database**: Switch from SQLite to **PostgreSQL** for concurrent write handling.
-   **Framework**: Scale backend to **Django** if complex admin features are needed.
-   **Authentication**: Implement **JWT (JSON Web Tokens)** for a stateless API-driven architecture (better for mobile apps).
-   **Features**: Add email verification, historical data charts, and favorite cities list.
