"""
seed.py
-------
Populates the database with sample data for development and testing.

Run with:
    python seed.py

This script:
    1. Drops and recreates all tables (fresh start).
    2. Creates 3 users with hashed passwords.
    3. Creates 15 journal entries spread across those users.

WARNING: This will ERASE all existing data. Do not run in production.
"""

from faker import Faker
from app import app
from models import db, User, JournalEntry

fake = Faker()

# Sample moods to assign randomly
MOODS = ["happy", "calm", "anxious", "excited", "sad", "motivated", "tired", "grateful", None]

def seed():
    with app.app_context():
        print("Dropping all tables...")
        db.drop_all()

        print("Creating all tables...")
        db.create_all()

        # ------------------------------------------------------------------ #
        # Create users
        # ------------------------------------------------------------------ #
        print("Seeding users...")

        users = []

        # A predictable test user so Postman / frontend tests are easy
        alice = User(username="alice", email="alice@example.com")
        alice.password = "password123"
        users.append(alice)

        bob = User(username="bob", email="bob@example.com")
        bob.password = "password123"
        users.append(bob)

        # A third user generated with Faker
        carol_name = fake.user_name()
        carol = User(username=carol_name, email=fake.email())
        carol.password = "password123"
        users.append(carol)

        db.session.add_all(users)
        db.session.commit()
        print(f"  Created {len(users)} users.")

        # ------------------------------------------------------------------ #
        # Create journal entries
        # ------------------------------------------------------------------ #
        print("Seeding journal entries...")

        entries = []

        # 7 entries for alice
        for _ in range(7):
            entries.append(JournalEntry(
                title=fake.sentence(nb_words=5).rstrip("."),
                content=fake.paragraph(nb_sentences=4),
                mood=fake.random_element(MOODS),
                user_id=alice.id,
            ))

        # 5 entries for bob
        for _ in range(5):
            entries.append(JournalEntry(
                title=fake.sentence(nb_words=5).rstrip("."),
                content=fake.paragraph(nb_sentences=3),
                mood=fake.random_element(MOODS),
                user_id=bob.id,
            ))

        # 3 entries for carol
        for _ in range(3):
            entries.append(JournalEntry(
                title=fake.sentence(nb_words=4).rstrip("."),
                content=fake.paragraph(nb_sentences=2),
                mood=fake.random_element(MOODS),
                user_id=carol.id,
            ))

        db.session.add_all(entries)
        db.session.commit()
        print(f"  Created {len(entries)} journal entries.")

        # ------------------------------------------------------------------ #
        # Summary
        # ------------------------------------------------------------------ #
        print("\n✅ Database seeded successfully!")
        print(f"   Users   : {User.query.count()}")
        print(f"   Entries : {JournalEntry.query.count()}")
        print("\nTest credentials (all passwords = 'password123'):")
        for u in User.query.all():
            print(f"   {u.email}")


if __name__ == "__main__":
    seed()
