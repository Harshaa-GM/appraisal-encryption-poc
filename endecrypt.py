import os
import sqlite3
from cryptography.fernet import Fernet, InvalidToken


DB_NAME = "appraisal.db"


def get_cipher() -> Fernet:
    key = os.getenv("FERNET_KEY")
    if not key:
        raise ValueError("FERNET_KEY is not set in environment variables.")
    return Fernet(key.encode())


def init_db() -> None:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS manager_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            manager_id INTEGER NOT NULL,
            encrypted_comment BLOB NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_manager_comment(employee_id: int, manager_id: int, comment: str) -> int:
    cipher = get_cipher()
    encrypted_comment = cipher.encrypt(comment.encode("utf-8"))

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO manager_reviews (employee_id, manager_id, encrypted_comment)
        VALUES (?, ?, ?)
    """, (employee_id, manager_id, encrypted_comment))

    review_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return review_id


def get_manager_comment(review_id: int) -> dict:
    cipher = get_cipher()

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, employee_id, manager_id, encrypted_comment
        FROM manager_reviews
        WHERE id = ?
    """, (review_id,))

    row = cursor.fetchone()
    conn.close()

    if not row:
        raise ValueError(f"No review found for id {review_id}")

    review_id, employee_id, manager_id, encrypted_comment = row

    try:
        decrypted_comment = cipher.decrypt(encrypted_comment).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Decryption failed. Invalid key or corrupted data.") from exc

    return {
        "review_id": review_id,
        "employee_id": employee_id,
        "manager_id": manager_id,
        "comment": decrypted_comment
    }


if __name__ == "__main__":
    init_db()

    comment_text = "Employee needs improvement in teamwork and deadline ownership."

    review_id = save_manager_comment(
        employee_id=101,
        manager_id=9001,
        comment=comment_text
    )
    print(f"Saved review with ID: {review_id}")

    review = get_manager_comment(review_id)
    print("Decrypted review from DB:")
    print(review)