"""
schema.py - Week 10: create the tables.
"""


def create_user_table(conn):
    """Create the users table if it is not there yet
    Also adding security fields."""
    cur = conn.cursor()

    # Create the users table if it does not exist 
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user',
            failed_attempts INTEGER NOT NULL DEFAULT 0,
            locked_until TEXT,
            security_question TEXT,
            security_answer_hash TEXT,
            profile_picture BLOB
            )
    """)

    # Check the columns currently stored in the users table
    cur.execute("PRAGMA table_info(users)")

    # Storing the names of the existing columns in a list
    columns = [column[1] for column in cur.fetchall()]

    # Adding failed_attempts if the existing table does not have it
    if "failed_attempts" not in columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN failed_attempts INTEGER DEFAULT 0"
        )

    # Adding locked_until if the existing table does not have it
    if "locked_until" not in columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN locked_until TEXT"
        )

    # Adding security question if it does not exist, I added it as a password recovery option
    if "security_question" not in columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN security_question TEXT"
        )

    # Adding security_answer_hash if it does not exist, hashed answers which are not stored as actual words
    if "security_answer_hash" not in columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN security_answer_hash TEXT"
        )

    if "profile_picture" not in columns:
        cur.execute(
            "ALTER TABLE users ADD COLUMN profile_picture BLOB"
        )
        
    conn.commit()
