import os
import re
import secrets
import smtplib
import ssl
import sqlite3
from datetime import date, datetime, timedelta
from email.message import EmailMessage

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash
from dotenv import load_dotenv


# ---------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(
    os.path.join(BASE_DIR, ".env"),
    override=True
)

INSTANCE_DIR = os.path.join(BASE_DIR, "instance")

os.makedirs(INSTANCE_DIR, exist_ok=True)

DATABASE = os.path.join(
    INSTANCE_DIR,
    "moviemagic.db"
)

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY is missing from .env")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# ---------------------------------------------------------------------
# DATABASE
# ---------------------------------------------------------------------

def get_db_connection():
    connection = sqlite3.connect(DATABASE, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    connection = get_db_connection()

    locations = {
        "Hyderabad": [
            "PVR Cinemas - Inorbit Mall",
            "AMB Cinemas - Gachibowli",
            "INOX - GSM Mall"
        ],
        "Bangalore": [
            "PVR Cinemas - Orion Mall",
            "INOX - Garuda Mall",
            "Cinepolis - Royal Meenakshi Mall"
        ],
        "Chennai": [
            "PVR Cinemas - VR Chennai",
            "INOX - EA Mall",
            "AGS Cinemas - T Nagar"
        ]
    }

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS shows (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER NOT NULL,
                theatre TEXT NOT NULL,
                location TEXT NOT NULL,
                show_date TEXT NOT NULL,
                show_time TEXT NOT NULL,
                ticket_price REAL NOT NULL,
                total_seats INTEGER NOT NULL DEFAULT 96
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_reference TEXT NOT NULL UNIQUE,
                user_id INTEGER NOT NULL,
                show_id INTEGER NOT NULL,
                total_amount REAL NOT NULL,
                booking_status TEXT DEFAULT 'Confirmed',
                booked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(show_id) REFERENCES shows(id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS booked_seats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_id INTEGER NOT NULL,
                show_id INTEGER NOT NULL,
                seat_number TEXT NOT NULL,
                FOREIGN KEY(booking_id) REFERENCES bookings(id),
                FOREIGN KEY(show_id) REFERENCES shows(id),
                UNIQUE(show_id, seat_number)
            )
        """)

        connection.commit()

        showtimes = [
            ("10:00", 180),
            ("13:30", 200),
            ("17:00", 220),
            ("20:30", 250)
        ]

        for movie in movies:

            for location, theatres in locations.items():

                for theatre in theatres:

                    for day in range(7):

                        show_date = (
                            date.today() + timedelta(days=day)
                        ).isoformat()

                        for show_time, price in showtimes:

                            existing = connection.execute("""
                                SELECT id FROM shows
                                WHERE movie_id = ?
                                AND theatre = ?
                                AND show_date = ?
                                AND show_time = ?
                            """, (
                                movie["id"],
                                theatre,
                                show_date,
                                show_time
                            )).fetchone()

                            if existing is None:

                                connection.execute("""
                                    INSERT INTO shows (
                                        movie_id,
                                        theatre,
                                        location,
                                        show_date,
                                        show_time,
                                        ticket_price,
                                        total_seats
                                    )
                                    VALUES (?, ?, ?, ?, ?, ?, ?)
                                """, (
                                    movie["id"],
                                    theatre,
                                    location,
                                    show_date,
                                    show_time,
                                    price,
                                    40
                                ))

        connection.commit()

    finally:
        connection.close()



# CSRF protection is enabled for all POST forms.
csrf = CSRFProtect(app)


# ---------------------------------------------------------------------
# MOVIE DATA
# ---------------------------------------------------------------------

movies = [
    {
        "id": 1,
        "title": "Interstellar",
        "genre": "Sci-Fi",
        "language": "English",
        "rating": "8.7",
        "duration": "2h 49m",
        "location": "Hyderabad",
        "poster": "poster-one",
         "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRN6MBU9VxzNxqU0gzzOsgDR0Mpxn4_6BDHIzD-Xc8YaQ&s=10",
        "description": (
            "A team of explorers travels beyond this galaxy "
            "to discover a new home for humanity."
        ),
    },
    {
        "id": 2,
        "title": "Inception",
        "genre": "Thriller",
        "language": "English",
        "rating": "8.8",
        "duration": "2h 28m",
        "location": "Hyderabad",
        "poster": "poster-two",
         "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRh6Aal13HUFHLMJYB0XMKVlj0P6ZKN6Zi4seKOfNy2sQ&s=10",
        "description": (
            "A skilled thief enters people's dreams to steal "
            "secrets and attempt an impossible mission."
        ),
    },
    {
        "id": 3,
        "title": "3 Idiots",
        "genre": "Comedy",
        "language": "Hindi",
        "rating": "8.4",
        "duration": "2h 50m",
        "location": "Bangalore",
        "poster": "poster-three",
        "image": "https://m.media-amazon.com/images/M/MV5BNzc4ZWQ3NmYtODE0Ny00YTQ4LTlkZWItNTBkMGQ0MmUwMmJlXkEyXkFqcGc@._V1_FMjpg_UX1000_.jpg",
        "description": (
            "Three engineering students navigate friendship, "
            "education and the pressures of academic life."
        ),
    },
    {
        "id": 4,
        "title": "Avatar",
        "genre": "Adventure",
        "language": "English",
        "rating": "7.9",
        "duration": "3h 12m",
        "location": "Hyderabad",
        "poster": "poster-four",
         "image": "https://m.media-amazon.com/images/M/MV5BMDEzMmQwZjctZWU2My00MWNlLWE0NjItMDJlYTRlNGJiZjcyXkEyXkFqcGc@._V1_.jpg",
        "description": (
            "A human explorer becomes involved in the struggle "
            "to protect an extraordinary alien world."
        ),
    },
    {
        "id": 5,
        "title": "Dangal",
        "genre": "Drama",
        "language": "Hindi",
        "rating": "8.3",
        "duration": "2h 41m",
        "location": "Chennai",
        "poster": "poster-five",
         "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTkvDkwdD3o30hJCXDIUzEF6bqZqqBm6XdSuy7-vRoVTqhOAF6-e9SuwROk&s=10",
        "description": (
            "A former wrestler trains his daughters to compete "
            "in wrestling against social expectations."
        ),
    },
    {
        "id": 6,
        "title": "The Dark Knight",
        "genre": "Action",
        "language": "English",
        "rating": "9.0",
        "duration": "2h 32m",
        "location": "Bangalore",
        "poster": "poster-six",
         "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR0xfWVeCCgyl4PE9Oe52Pd9Enx2y-aSnPLRPnW-f1ShlmtWXH3wzky1V8&s=10",
        "description": (
            "Batman faces a dangerous criminal who threatens "
            "the stability of Gotham City."
        ),
    },
]


def find_movie(movie_id):
    """Return a movie dictionary by ID, or None."""
    return next((movie for movie in movies if movie["id"] == movie_id), None)


# ---------------------------------------------------------------------
# EMAIL NOTIFICATION
# ---------------------------------------------------------------------

def send_booking_email(
    recipient,
    customer_name,
    movie_title,
    booking_reference,
    theatre,
    location,
    show_date,
    show_time,
    seats,
    total_amount
):

    email_address = os.getenv("MAIL_USERNAME")
    email_password = os.getenv("MAIL_PASSWORD")

    if not email_address or not email_password:
        app.logger.error("Gmail credentials missing.")
        return False

    message = EmailMessage()

    message["Subject"] = "Movie Magic - Booking Confirmation"
    message["From"] = email_address
    message["To"] = recipient

    message.set_content(f"""
Hello {customer_name},

Your Movie Magic booking has been confirmed!

BOOKING DETAILS

Movie: {movie_title}

Booking Reference: {booking_reference}

Theatre: {theatre}

Location: {location}

Date: {show_date}

Time: {show_time}

Seats: {", ".join(seats)}

Total Amount: Rs. {total_amount:.2f}

Booking Status: CONFIRMED

Thank you for choosing Movie Magic!

Movie Magic Team
""")

    try:

        context = ssl.create_default_context()

        # Connect using Gmail SMTP port 587

        with smtplib.SMTP(
            "smtp.gmail.com",
            587,
            timeout=30
        ) as server:

            server.ehlo()

            server.starttls(context=context)

            server.ehlo()

            server.login(
                email_address,
                email_password
            )

            server.send_message(message)

        app.logger.info(
            "Confirmation email successfully sent to %s",
            recipient
        )

        return True

    except Exception:

        app.logger.exception(
            "Email delivery failed for booking %s",
            booking_reference
        )

        return False


# ---------------------------------------------------------------------
# HOME PAGE AND MOVIE BROWSING
# ---------------------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html", movies=movies)


@app.route("/movies")
def movie_list():
    search = request.args.get("search", "").strip().lower()
    show_date = request.args.get("show_date", "").strip()
    genre = request.args.get("genre", "").strip()
    language = request.args.get("language", "").strip()
    location = request.args.get("location", "").strip()

    filtered_movies = movies

    if search:
        filtered_movies = [
            movie for movie in filtered_movies
            if search in movie["title"].lower()
        ]

    if genre:
        filtered_movies = [
            movie for movie in filtered_movies
            if movie["genre"] == genre
        ]

    if language:
        filtered_movies = [
            movie for movie in filtered_movies
            if movie["language"] == language
        ]

    if location:
        filtered_movies = [
            movie for movie in filtered_movies
            if movie["location"].lower() == location.lower()
        ]

    return render_template(
        "movies.html",
        movies=filtered_movies,
        search=search,
        selected_date=show_date,
        selected_genre=genre,
        selected_language=language,
        selected_location=location,
    )


@app.route("/movie/<int:movie_id>")
def movie_details(movie_id):
    movie = find_movie(movie_id)

    if movie is None:
        abort(404)

    return render_template("movie_details.html", movie=movie)


# ---------------------------------------------------------------------
# SHOWTIMES AND SEAT SELECTION
# ---------------------------------------------------------------------

@app.route("/book/<int:movie_id>")
def showtimes(movie_id):

    if not session.get("user_id"):
        flash("Please login to book tickets.", "error")
        return redirect(url_for("login"))

    movie = find_movie(movie_id)

    if movie is None:
        abort(404)

    selected_date = request.args.get("date", "")
    selected_location = request.args.get("location", "")

    connection = get_db_connection()

    try:

        query = """
            SELECT *
            FROM shows
            WHERE movie_id = ?
              AND show_date >= ?
        """

        params = [movie_id, date.today().isoformat()]

        if selected_date:
            query += " AND show_date = ?"
            params.append(selected_date)

        if selected_location:
            query += " AND location = ?"
            params.append(selected_location)

        query += " ORDER BY show_date, show_time"

        shows = connection.execute(
            query,
            params
        ).fetchall()

        locations = connection.execute(
            """
            SELECT DISTINCT location
            FROM shows
            WHERE movie_id = ?
            ORDER BY location
            """,
            (movie_id,)
        ).fetchall()

    finally:
        connection.close()

    return render_template(
        "showtimes.html",
        movie=movie,
        shows=shows,
        locations=locations,
        selected_date=selected_date,
        selected_location=selected_location
    )


@app.route("/seats/<int:show_id>")
def seat_selection(show_id):
    if not session.get("user_id"):
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    connection = get_db_connection()
    try:
        show = connection.execute(
            "SELECT * FROM shows WHERE id = ?",
            (show_id,),
        ).fetchone()

        if show is None:
            abort(404)

        movie = find_movie(show["movie_id"])
        if movie is None:
            abort(404)

        booked_rows = connection.execute(
            """
            SELECT seat_number
            FROM booked_seats
            WHERE show_id = ?
            """,
            (show_id,),
        ).fetchall()

        booked_seats = [row["seat_number"] for row in booked_rows]
    finally:
        connection.close()

    return render_template(
        "seats.html",
        show=show,
        movie=movie,
        booked_seats=booked_seats,
    )


# ---------------------------------------------------------------------
# BOOKING CREATION
# ---------------------------------------------------------------------

@app.route("/confirm-booking/<int:show_id>", methods=["POST"])
def confirm_booking(show_id):
    user_id = session.get("user_id")
    if not user_id:
        flash("Please login to continue.", "error")
        return redirect(url_for("login"))

    selected_seats = [
        seat.strip().upper()
        for seat in request.form.get("selected_seats", "").split(",")
        if seat.strip()
    ]

    valid_seats = {
        f"{row}{number}"
        for row in "ABCDEFGH"
        for number in range(1, 13)
    }
    if (
        not selected_seats
        or len(selected_seats) > 8
        or len(set(selected_seats)) != len(selected_seats)
        or not set(selected_seats).issubset(valid_seats)
    ):
        flash("Invalid seat selection.", "error")
        return redirect(url_for("seat_selection", show_id=show_id))

    connection = get_db_connection()
    reference = None
    email_details = None

    try:
        # Acquire a write lock so two requests cannot book the same seats
        # simultaneously.
        connection.execute("BEGIN IMMEDIATE")

        show = connection.execute(
            "SELECT * FROM shows WHERE id = ?",
            (show_id,),
        ).fetchone()

        if show is None:
            raise ValueError("Show not found.")

        if show["show_date"] < date.today().isoformat():
            raise ValueError("This show has already expired.")

        placeholders = ",".join("?" for _ in selected_seats)
        existing = connection.execute(
            f"""
            SELECT seat_number
            FROM booked_seats
            WHERE show_id = ?
              AND seat_number IN ({placeholders})
            """,
            [show_id] + selected_seats,
        ).fetchall()

        if existing:
            connection.rollback()
            flash("Some selected seats are already booked.", "error")
            return redirect(url_for("seat_selection", show_id=show_id))

        user = connection.execute(
            """
            SELECT id, name, email
            FROM users
            WHERE id = ?
            """,
            (user_id,),
        ).fetchone()

        if user is None:
            raise ValueError("Your account could not be found. Please login again.")

        movie = find_movie(show["movie_id"])
        if movie is None:
            raise ValueError("Movie information could not be found.")

        total_amount = len(selected_seats) * float(show["ticket_price"])
        reference = "MM" + secrets.token_hex(5).upper()

        cursor = connection.execute(
            """
            INSERT INTO bookings
                (booking_reference, user_id, show_id, total_amount)
            VALUES (?, ?, ?, ?)
            """,
            (reference, user_id, show_id, total_amount),
        )
        booking_id = cursor.lastrowid

        for seat in selected_seats:
            connection.execute(
                """
                INSERT INTO booked_seats
                    (booking_id, show_id, seat_number)
                VALUES (?, ?, ?)
                """,
                (booking_id, show_id, seat),
            )

        # Save the booking before attempting email delivery.
        connection.commit()

        email_details = {
            "recipient": user["email"],
            "customer_name": user["name"],
            "movie_title": movie["title"],
            "booking_reference": reference,
            "theatre": show["theatre"],
            "location": show["location"],
            "show_date": show["show_date"],
            "show_time": show["show_time"],
            "seats": selected_seats,
            "total_amount": total_amount,
        }

    except ValueError as error:
        connection.rollback()
        flash(str(error), "error")
        return redirect(url_for("seat_selection", show_id=show_id))

    except sqlite3.IntegrityError:
        connection.rollback()
        app.logger.exception("Booking integrity conflict.")
        flash("One or more seats were just booked. Please choose again.", "error")
        return redirect(url_for("seat_selection", show_id=show_id))

    except Exception:
        connection.rollback()
        app.logger.exception("Booking creation failed.")
        flash("Booking could not be completed. Please try again.", "error")
        return redirect(url_for("seat_selection", show_id=show_id))

    finally:
        connection.close()

    # Email is deliberately outside the database transaction.
    # A mail server failure must not undo a confirmed booking.
    if email_details:
        email_sent = send_booking_email(**email_details)
        if not email_sent:
            app.logger.warning(
                "Booking %s is confirmed, but its email was not sent.",
                reference,
            )

    return redirect(
        url_for("booking_confirmation", reference=reference)
    )


# ---------------------------------------------------------------------
# BOOKING CONFIRMATION
# ---------------------------------------------------------------------

@app.route("/booking-confirmation/<reference>")
def booking_confirmation(reference):

    user_id = session.get("user_id")

    if not user_id:
        flash("Please login to view your booking.", "error")
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:

        booking = connection.execute("""
            SELECT
                bookings.*,
                shows.movie_id,
                shows.show_date,
                shows.show_time,
                shows.theatre,
                shows.location
            FROM bookings
            JOIN shows
            ON bookings.show_id = shows.id
            WHERE bookings.booking_reference = ?
            AND bookings.user_id = ?
        """, (reference, user_id)).fetchone()

        if booking is None:
            abort(404)

        seat_rows = connection.execute("""
            SELECT seat_number
            FROM booked_seats
            WHERE booking_id = ?
            ORDER BY seat_number
        """, (booking["id"],)).fetchall()

        selected_seats = [
            row["seat_number"]
            for row in seat_rows
        ]

    finally:
        connection.close()

    movie = find_movie(booking["movie_id"])

    return render_template(
        "confirmation.html",
        booking=booking,
        movie=movie,
        seats=seat_rows,
        selected_seats=selected_seats,
    )
# ---------------------------------------------------------------------
# USER REGISTRATION
# ---------------------------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or len(name) > 80:
            flash("Please enter a valid name.", "error")
            return redirect(url_for("register"))

        if len(email) > 254 or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email,
        ):
            flash("Please enter a valid email address.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        password_hash = generate_password_hash(password)
        connection = get_db_connection()

        try:
            connection.execute(
                """
                INSERT INTO users (name, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (name, email, password_hash),
            )
            connection.commit()
            flash("Account created successfully. Please login.", "success")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            connection.rollback()
            flash("This email is already registered.", "error")
            return redirect(url_for("register"))

        except Exception:
            connection.rollback()
            app.logger.exception("Registration failed.")
            flash("Unable to create account. Please try again.", "error")
            return redirect(url_for("register"))

        finally:
            connection.close()

    return render_template("register.html")


# ---------------------------------------------------------------------
# LOGIN AND LOGOUT
# ---------------------------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()
        try:
            user = connection.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,),
            ).fetchone()
        finally:
            connection.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash("Login successful!", "success")
            return redirect(url_for("home"))

        flash("Invalid email or password.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


# ---------------------------------------------------------------------
# MY BOOKINGS
# ---------------------------------------------------------------------

@app.route("/my-bookings")
def my_bookings():
    user_id = session.get("user_id")
    if not user_id:
        flash("Please login to view your bookings.", "error")
        return redirect(url_for("login"))

    connection = get_db_connection()
    try:
        bookings = connection.execute(
            """
            SELECT
                bookings.*,
                shows.movie_id,
                shows.show_date,
                shows.show_time,
                shows.theatre,
                shows.location
            FROM bookings
            JOIN shows ON bookings.show_id = shows.id
            WHERE bookings.user_id = ?
            ORDER BY bookings.id DESC
            """,
            (user_id,),
        ).fetchall()

        booking_list = []
        for row in bookings:
            booking = dict(row)
            movie = find_movie(booking["movie_id"])
            booking["movie_title"] = (
                movie["title"] if movie else "Unknown Movie"
            )

            seat_rows = connection.execute(
                """
                SELECT seat_number
                FROM booked_seats
                WHERE booking_id = ?
                ORDER BY seat_number
                """,
                (booking["id"],),
            ).fetchall()
            booking["seats"] = [seat["seat_number"] for seat in seat_rows]
            booking_list.append(booking)

    finally:
        connection.close()

    return render_template(
        "my_bookings.html",
        bookings=booking_list,
    )


# ---------------------------------------------------------------------
# APPLICATION STARTUP
# ---------------------------------------------------------------------

if __name__ == "__main__":
    initialize_database()
    # Debug mode is for local development only.
    app.run(host="127.0.0.1", port=5000, debug=True)
