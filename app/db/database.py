from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Brand(Base):
    __tablename__ = "brands"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(Text)
    url = Column(String)
    
    images = relationship("TagImage", back_populates="brand")

class TagImage(Base):
    __tablename__ = "tag_images"
    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"))
    image_url = Column(String, nullable=False)
    local_path = Column(String)
    alt_text = Column(String)
    
    brand = relationship("Brand", back_populates="images")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
