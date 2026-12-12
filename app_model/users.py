"""
users.py - Week 10: everything about users, now stored in the database.

generate_hash and is_valid_hash are the Week 9 functions, unchanged.
register_user and login_user keep the same shape: they return (True or False, message).
"""

import sqlite3

import bcrypt

# importing tools to calculate when an account starts and expires
from datetime import datetime, timedelta, timezone



# ---- passwords (Week 9) -----------------------------------------------------

def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# ---- SQL: create, read, update, delete -------------------------------------

def add_user(conn, username, password_hash, security_question, security_answer_hash, role="user"):
    """Insert a new user with their password recovery details."""   # added security details
    # Create a cursor to execute the database command
    cur = conn.cursor()
    # Save the user's account and password recovery information
    cur.execute(
        """INSERT INTO users
           (username, password_hash, role, security_question, security_answer_hash)
           VALUES (?, ?, ?, ?, ?)""",
        (username, password_hash, role, security_question, security_answer_hash)
    )
    # Save the new account in the database
    conn.commit()



def get_user(conn, username):
    """Retrieve one user's account and security details, or None."""
    cur = conn.cursor()
    # Retrieving account details in a specific order
    cur.execute(
        """SELECT id, username, password_hash, role,
                  failed_attempts, locked_until
           FROM users
           WHERE username = ?""",
        (username.strip(),)
    )

    # Return the matching user's details, or None if not found
    return cur.fetchone()

def get_security_question(conn, username):
    """Retrieve the security question for a username."""
    cur = conn.cursor()
    # Retrieve the question associated with the supplied username
    cur.execute(
        "SELECT security_question FROM users WHERE username = ?",
        (username.strip(),)
    )
    # Return the question, or None if the account does not exist
    result = cur.fetchone()

    return result[0] if result else None

def verify_security_answer(conn, username, answer):
    """Check whether the supplied security answer is correct."""
    # Create a cursor to retrieve the stored answer hash
    cur = conn.cursor()
    # Retrieve the hashed security answer for this account
    cur.execute(
        "SELECT security_answer_hash FROM users WHERE username = ?",
        (username.strip(),)
    )
    result = cur.fetchone()
    # Stop if the account does not exist
    if result is None:
        return False
    # Clean the supplied answer before checking it, 
    clean_answer = answer.strip().lower()

    # Compare the answer with the stored bcrypt hash
    return is_valid_hash(clean_answer, result[0])

def reset_password(conn, username, new_password):
    """Update a user's password after successful recovery."""
        # Enforce the minimum password length
    if len(new_password) < 8:
        return False
    # Require an uppercase letter
    if not any(char.isupper() for char in new_password):
        return False
    # Require a lowercase letter
    if not any(char.islower() for char in new_password):
        return False
    # Require a number
    if not any(char.isdigit() for char in new_password):
        return False
    # Require a special character
    if not any(not char.isalnum() for char in new_password):
        return False
    
    # Create a new hash for the replacement password
    new_password_hash = generate_hash(new_password)
    # Update the stored password hash and clear any lockout
    cur = conn.cursor()
    cur.execute(
        """UPDATE users
           SET password_hash = ?, failed_attempts = 0, locked_until = NULL
           WHERE username = ?""",
        (new_password_hash, username.strip())
    )
    # Save the updated password
    conn.commit()

    return cur.rowcount == 1

def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()


def update_role(conn, username, new_role):
    """UPDATE one user's role."""
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()


def delete_user(conn, username):
    """DELETE one user. (Without the WHERE it would delete everybody!)"""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()


# ---- register and log in (Week 9, now using the database) --------------------

# Register a user with their password recovery details
def register_user(conn, username, password, security_question, security_answer):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip()
    if username == "":
        return False, "Username cannot be empty."
    # Check that the password has at least 8 characters
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    # Require at least one uppercase letter
    if not any(char.isupper() for char in password):
        return False, "Password must contain an uppercase letter."
    # Require at least one lowercase letter
    if not any(char.islower() for char in password):
        return False, "Password must contain a lowercase letter."
    # Require at least one number
    if not any(char.isdigit() for char in password):
        return False, "Password must contain a number."
    # Require at least one special character
    if not any(not char.isalnum() for char in password):
        return False, "Password must contain a special character."
    # to make sure that the user has selected a security question for passord recovery
    if not security_question:
        return False, "Please choose a security question."
    # to make sure the user has provided an answer for the security answer
    if not security_answer.strip():
        return False, "Please provide a security answer."
    try:
        # Removing extra spaces and make the answer case insensitive 
        clean_answer = security_answer.strip().lower()
        # Hash the security answer before storing it
        answer_hash = generate_hash(clean_answer)
        # Save the account with its password recovery details
        add_user(
            conn,
            username,
            generate_hash(password),
            security_question,
            answer_hash
        )
    except sqlite3.IntegrityError:          # the UNIQUE rule on username
        return False, "That username is already taken."
    return True, "Registered. You can log in now."



def login_user(conn, username, password):
    """Check login details and enforce a 10-minute account lockout."""

    # Finding the account using the supplied username
    user = get_user(conn, username.strip())

    # Using the same error message for unknown usernames and wrong passwords
    if user is None:
        return False, "Wrong username or password."

    # Reading how many failed attempts user has and the locked out time for three failed attempts
    failed_attempts = user[4]   # retrieve user's failed login count
    locked_until = user[5]

    # Get the current time using UTC
    now = datetime.now(timezone.utc)

    # Check whether this account currently has an active lockout
    if locked_until is not None:
        unlock_time = datetime.fromisoformat(locked_until)

        # Make sure the stored time uses UTC
        if unlock_time.tzinfo is None:
            unlock_time = unlock_time.replace(tzinfo=timezone.utc)

        # if user tries login after three unsuccessful attempts 
        # Refuse login while the 10-minute lockout is still active
        if now < unlock_time:   # checking if account is still locked
            return False, "Account temporarily locked. Please try again later."

        # When the lockout has expired, the failed attempts counter must reset
        failed_attempts = 0

        cur = conn.cursor()
        cur.execute(
            "UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE username = ?",
            (username.strip(),)
        )
        conn.commit()

    # Checking whether the supplied password matches the stored bcrypt hash
    if is_valid_hash(password, user[2]):

        # Successful login after a failed trial it should reset failed attempts and remove any lockout
        cur = conn.cursor()
        cur.execute(
            "UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE username = ?",
            (username.strip(),)
        )
        conn.commit()

        return True, "Welcome back!"

    # Incorrect password must increase the failed-attempt counter to ensure attempts do not exceed the maximum of 3
    failed_attempts += 1

    cur = conn.cursor()

    # Lock the account after the third incorrect attempt
    if failed_attempts >= 3:
        # Calculate when the 10-minute lockout will expire
        unlock_time = now + timedelta(minutes=10)

        cur.execute(
            "UPDATE users SET failed_attempts = ?, locked_until = ? WHERE username = ?",
            (failed_attempts, unlock_time.isoformat(), username.strip())
        )
        conn.commit()

        return False, "Too many failed attempts. Account locked for 10 minutes."

    # Saving the updated failed-attempt count
    cur.execute(
        "UPDATE users SET failed_attempts = ? WHERE username = ?",
        (failed_attempts, username.strip())
    )
    conn.commit()

    # Telling the user how many attempts they have left
    attempts_left = 3 - failed_attempts

    return False, f"Wrong username or password. {attempts_left} attempt(s) remaining."



def migrate_users_file(conn, path):
    """Copy the users from the Week 9 users.txt into the database. Returns how many were added."""
    if not path.exists():
        return 0
    added = 0
    with open(path, "r") as file:
        for line in file:
            name, password_hash = line.strip().split(",", 1)
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1
    return added

def update_profile_picture(conn, username, image_data):
    """Save a user's profile picture."""
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET profile_picture = ? WHERE username = ?",
        (image_data, username)
    )
    conn.commit()


def get_profile_picture(conn, username):
    """Retrieve a user's profile picture."""
    cur = conn.cursor()
    cur.execute(
        "SELECT profile_picture FROM users WHERE username = ?",
        (username,)
    )
    result = cur.fetchone()
    return result[0] if result else None