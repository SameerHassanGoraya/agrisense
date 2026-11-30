from app.core.security import hash_password
from app.db.session import Base, SessionLocal, engine
from app.models import Farm, FarmMembership, Role, User

Base.metadata.create_all(bind=engine)
db = SessionLocal()
try:
    existing = db.query(User).filter(User.email == "owner@agrisense.local").first()
    if existing is None:
        farm = Farm(name="Sameer's Demo Farm", location="Gujranwala", preferred_units="metric")
        owner = User(
            email="owner@agrisense.local",
            full_name="Sameer Hassan",
            password_hash=hash_password("password123"),
        )
        db.add_all([farm, owner])
        db.flush()
        db.add(FarmMembership(farm_id=farm.id, user_id=owner.id, role=Role.OWNER.value))
        db.commit()
        print(f"Created demo owner: owner@agrisense.local / password123; farm_id={farm.id}")
    else:
        print("Demo owner already exists")
finally:
    db.close()
