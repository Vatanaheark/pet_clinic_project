from __future__ import annotations
from datetime import datetime

from sqlalchemy import (
    create_engine,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Text,
)
from sqlalchemy.orm import (
    declarative_base,
    relationship,
    sessionmaker,
    Mapped,
    mapped_column,
)

# -----------------------------
# DATABASE SETUP
# -----------------------------
DATABASE_URL = "sqlite:///clinic.db"

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


# -----------------------------
# MODELS
# -----------------------------
class Owner(Base):
    __tablename__ = "owners"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    phone: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True)

    pets: Mapped[list["Pet"]] = relationship("Pet", back_populates="owner")


class Pet(Base):
    __tablename__ = "pets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    species: Mapped[str] = mapped_column(String, nullable=False)
    breed: Mapped[str | None] = mapped_column(String, nullable=True)
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)

    owner_id: Mapped[int] = mapped_column(ForeignKey("owners.id"))
    owner: Mapped["Owner"] = relationship("Owner", back_populates="pets")

    appointments: Mapped[list["Appointment"]] = relationship(
        "Appointment", back_populates="pet"
    )


class Veterinarian(Base):
    __tablename__ = "veterinarians"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    specialization: Mapped[str | None] = mapped_column(String, nullable=True)
    email: Mapped[str] = mapped_column(String, unique=True)

    appointments: Mapped[list["Appointment"]] = relationship(
        "Appointment", back_populates="veterinarian"
    )


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id"))
    veterinarian_id: Mapped[int] = mapped_column(ForeignKey("veterinarians.id"))
    appointment_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String, default="Scheduled")

    pet: Mapped["Pet"] = relationship("Pet", back_populates="appointments")
    veterinarian: Mapped["Veterinarian"] = relationship(
        "Veterinarian", back_populates="appointments"
    )


# -----------------------------
# CREATE TABLES
# -----------------------------
def init_db():
    Base.metadata.create_all(bind=engine)


# -----------------------------
# SAMPLE DATA
# -----------------------------
def seed_data():
    session = SessionLocal()

    # Owners
    owner1 = Owner(name="Alice Johnson", phone="555-1111", email="alice@example.com")
    owner2 = Owner(name="Bob Smith", phone="555-2222", email="bob@example.com")
    owner3 = Owner(name="Carol Davis", phone="555-3333", email="carol@example.com")

    session.add_all([owner1, owner2, owner3])
    session.commit()

    # Pets
    pet1 = Pet(name="Buddy", species="Dog", breed="Labrador", age=3, owner=owner1)
    pet2 = Pet(name="Mittens", species="Cat", breed="Siamese", age=2, owner=owner1)
    pet3 = Pet(name="Charlie", species="Dog", breed="Beagle", age=4, owner=owner2)
    pet4 = Pet(name="Luna", species="Cat", breed="Persian", age=1, owner=owner2)
    pet5 = Pet(name="Kiwi", species="Bird", breed="Parakeet", age=1, owner=owner3)
    pet6 = Pet(name="Rocky", species="Dog", breed="Bulldog", age=5, owner=owner3)

    session.add_all([pet1, pet2, pet3, pet4, pet5, pet6])
    session.commit()

    # Veterinarians
    vet1 = Veterinarian(name="Dr. Green", specialization="General", email="green@clinic.com")
    vet2 = Veterinarian(name="Dr. Brown", specialization="Surgery", email="brown@clinic.com")

    session.add_all([vet1, vet2])
    session.commit()

    # Appointments
    appt1 = Appointment(
        pet=pet1,
        veterinarian=vet1,
        appointment_date=datetime(2025, 1, 10, 10, 0),
        notes="Annual checkup",
        status="Completed",
    )

    appt2 = Appointment(
        pet=pet2,
        veterinarian=vet1,
        appointment_date=datetime(2025, 1, 12, 14, 0),
        notes="Vaccination",
        status="Scheduled",
    )

    appt3 = Appointment(
        pet=pet3,
        veterinarian=vet2,
        appointment_date=datetime(2025, 1, 15, 9, 30),
        notes="Surgery follow-up",
        status="Scheduled",
    )

    session.add_all([appt1, appt2, appt3])
    session.commit()

    print("Database seeded successfully.")
    session.close()


if __name__ == "__main__":
    init_db()
    seed_data()

