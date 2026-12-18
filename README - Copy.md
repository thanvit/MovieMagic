# Movie Magic – Online Movie Ticket Booking System

A full-stack movie ticket booking web application built using Python, Flask, SQLite, HTML, CSS and JavaScript.

Movie Magic provides users with a convenient platform to discover movies, explore showtimes, select seats and book cinema tickets through an interactive web interface.

---

## Project Preview

<!-- Add your homepage screenshot here -->

---

## Features

### User Management
- User registration and login.
- Secure session-based authentication.
- User logout functionality.

### Movie Discovery
- Browse available movies with movie posters.
- Search movies by title.
- Filter movies by genre, language and location.
- View detailed movie information.

### Ticket Booking
- Browse available showtimes.
- Interactive seat selection.
- Display available and occupied seats.
- Automatic booking reference generation.
- Booking confirmation.

### Booking Management
- View personal booking history.
- Access previous booking details.
- Email booking confirmation notifications.

### User Interface
- Cinematic homepage with an automatic movie poster slideshow.
- Responsive design.
- Interactive navigation and booking interface.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| HTML5 | Web page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Interactive functionality |
| Flask-WTF | Form handling and validation |
| SMTP | Email notifications |

---

## Project Structure

```text
MovieMagic/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── instance/
│
├── services/
│
├── utils/
│
├── templates/
│   ├── index.html
│   ├── movies.html
│   ├── login.html
│   ├── register.html
│   ├── movie_details.html
│   ├── showtimes.html
│   ├── seats.html
│   ├── confirmation.html
│   └── my_bookings.html
│
└── static/
    ├── css/
    │   └── style.css
    ├── images/
    └── js/
```

---

## Installation and Setup

### Prerequisites

- Python 3.9 or above.
- Git.
- A code editor such as Visual Studio Code.

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_LINK
```

### 2. Navigate to the Project Directory

```bash
cd MovieMagic
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

For Windows:

```bash
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the root directory.

Add the required configuration:

```env
SECRET_KEY=your_secret_key
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_gmail_app_password
```

Replace the placeholder values with your own credentials.

**Important:** Never upload your `.env` file or email credentials to GitHub.

### 7. Run the Application

```bash
python app.py
```

Open your browser and navigate to:

```text
http://127.0.0.1:5000
```

---

## Database

Movie Magic uses SQLite for storing application data, including:

- User account information.
- Movie showtimes.
- Seat availability.
- Booking information.
- Booking history.

---

## Screenshots

Screenshots of the application will be added here.

| Home Page | Movie Catalogue |
|---|---|
| Homepage screenshot | Movies page screenshot |

| Movie Details | Seat Selection |
|---|---|
| Details screenshot | Seats screenshot |

| Booking Confirmation | My Bookings |
|---|---|
| Confirmation screenshot | Booking history screenshot |

---

## Future Enhancements

- Online payment gateway integration.
- Admin dashboard.
- Dynamic movie management.
- Movie database API integration.
- Booking cancellation.
- PDF ticket generation.

---

## Author

Developed as a personal full-stack web development project.

**Developer:** Your Name

**GitHub:** Your GitHub Profile Link

---

## License

This project is developed for educational and portfolio purposes.