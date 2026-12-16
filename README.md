# Movie Magic – Online Movie Ticket Booking System

## Project Overview

Movie Magic is a web-based movie ticket booking application developed using Python and Flask.

The application allows users to browse movies, view available showtimes, select seats, and book movie tickets online.

It also provides user authentication, booking history, and email confirmation notifications.

## Features

- User Registration and Login
- Browse Movies
- Search and Filter Movies
- View Movie Details
- View Available Showtimes
- Interactive Seat Selection
- Real-time Seat Availability
- Secure Ticket Booking
- Unique Booking Reference Generation
- Email Booking Confirmation
- Booking History
- Responsive User Interface

## Technologies Used

- Python
- Flask
- SQLite
- HTML5
- CSS3
- JavaScript
- Flask-WTF
- SMTP (Gmail)

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_LINK
```

### 2. Navigate to the Project

```bash
cd MovieMagic
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Environment

Windows:

```bash
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project directory.

Configure:

```env
SECRET_KEY=your_secret_key
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_gmail_app_password
```

Never upload your `.env` file to GitHub.

### 7. Run the Application

```bash
python app.py
```

Open your browser:

http://127.0.0.1:5000

## Database

Movie Magic uses SQLite to store:

- User accounts
- Movie showtimes
- Booking information
- Selected seats

## Future Improvements

- Online Payment Integration
- Admin Dashboard
- Movie Management System
- Live Movie Database API
- Booking Cancellation
- PDF Ticket Generation

## Author

Developed as a personal full-stack web development project.