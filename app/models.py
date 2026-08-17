from sqlalchemy import (
    Column, Integer, String, ForeignKey, Text , UniqueConstraint , Index, DateTime, func, 
)
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import relationship
from app.database import Base

class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key = True,index = True)
    slug = Column(String(50), unique=True, nullable=False, index = True)
    name = Column(String(100), nullable = False)
    description = Column(Text, nullable = True)
    icon = Column(String(50), nullable = True)
    
    categoreis = relationship(
        "Categoriy", back_populates="service", cascade = "all, delete-orphan"
    )
    def __repr__(self):
        return f"<Service {self.slug}>"


class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key = True, index = True)
    service_id = Column(Integer, ForeignKey("services.id", ondelete = "CASCADE"),nullable = False)
    slug = Column(String(50), nullable = False)
    name = Column(String(100),nullable = False)

    service = relationship("Service",back_populates = "categories")
    commands = relationship(
        "Command", back_populates = "category",cascade ="all, delete-orphan"
    )
    __table_args__= (
        UniqueConstraint("service_id","slug", name="uq_category_service_slug"),
    )
    def __repr__(self):
        return f"<Category {self.slug}>"

class Command(Base):
    __tablename__ = "commands"
    id = Column(Integer, primary_key = True, index = True)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete = "CASCADE"), nullable = False)
    command = Column(String(500), nullable = False)
    short_description = Column(String(255), nullable = False)
    explanation = Column(Text, nullable = False)
    example = Column(Text, nullable = False)
    tags = Column(String(500), nullable = True)
    search_vector = Column(TSVECTOR, nullable = True)
    created_at = Column(DateTime(timezone=True),server_default = func.now())

    category = relationship("Category", back_populates="commands")
    favorites = relationship(
        " Favorite", back_populates="command", cascade = "all, delete-orphan"
    )
    __table_args__=(
        Index ("ix_command_search_vector","search_vector",postgresql_using="gin"),
    )
    def __repr__(self):
        return f"<Command {self.command[:30]}>"


class Favorite(Base):
    __tablename__ = "favorites"
    id = Column(Integer, primary_key = True, index = True)
    session_id = Column(String(100), nullable = False, index = True)
    command_id = Column(Integer, ForeignKey("commands.id",ondelete="CASCADE"), nullable = False)
    created_at = Column(DateTime(timezone = True), server_default = func.now())
    command = relationship("Command", back_populates = "favorites")

    __table_args__ = (
        UniqueConstraint("session_id","command_id",name="uq_favorites_session_command"),
    )
    def __repr__(self):
        return f"<Favorites session = {self.session_id} command_id = {self.command_id}>"

