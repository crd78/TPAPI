from app.core.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.zone import Zone
from app.models.source import Source
from app.core.security import get_password_hash

def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Create Admin
    admin_email = "admin@ecotrack.com"
    if not db.query(User).filter(User.email == admin_email).first():
        admin = User(
            email=admin_email,
            hashed_password=get_password_hash("admin123"),
            role="admin",
            is_active=True
        )
        db.add(admin)
        print("Admin user created: admin@ecotrack.com / admin123")

    # Create User
    user_email = "user@ecotrack.com"
    if not db.query(User).filter(User.email == user_email).first():
        user = User(
            email=user_email,
            hashed_password=get_password_hash("user123"),
            role="user",
            is_active=True
        )
        db.add(user)
        print("Normal user created: user@ecotrack.com / user123")

    # Create Zone
    if not db.query(Zone).first():
        zone = Zone(name="Paris", postal_code="75000")
        db.add(zone)
        print("Zone created: Paris")

    # Create Source
    if not db.query(Source).first():
        source = Source(name="AirParif", url="https://airparif.asso.fr", description="Air Quality in Paris")
        db.add(source)
        print("Source created: AirParif")

    db.commit()
    db.close()

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Database initialized!")
