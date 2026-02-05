from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Enum, ForeignKey, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
import datetime
from .config import config

Base = declarative_base()

class Provider(Base):
    __tablename__ = 'providers'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    network_type = Column(Enum('TDC', '3', 'TT', name='network_enum'), nullable=False)
    affiliate_link_template = Column(String)
    last_screenshot = Column(LargeBinary) # Store screenshot as BLOB
    plans = relationship("Plan", back_populates="provider")

class Plan(Base):
    __tablename__ = 'plans'
    id = Column(Integer, primary_key=True)
    provider_id = Column(Integer, ForeignKey('providers.id'))
    name = Column(String, nullable=False)
    product_type = Column(Enum('mobile', 'internet', 'mobile_broadband', 'mobile_entertainment', name='product_type_enum'), default='mobile', nullable=False)
    data_gb = Column(Integer, nullable=False) # 9999 for unlimited
    talk_hours = Column(String) # Can be 'Fri' or number
    download_speed = Column(Integer) # Mbit
    upload_speed = Column(Integer) # Mbit
    price_standard = Column(Float, nullable=False)
    price_intro = Column(Float)
    intro_months = Column(Integer, default=0)
    setup_cost = Column(Float, default=0.0)
    shipping_cost = Column(Float, default=0.0)
    last_scraped = Column(DateTime, default=func.now())
    
    provider = relationship("Provider", back_populates="plans")
    price_history = relationship("PriceHistory", back_populates="plan")

    @property
    def total_6_months(self):
        # Logic: ((monthly_price_intro * intro_duration) + (monthly_price_normal * (6 - intro_duration)) + setup_fee + shipping_fee)
        months_intro = self.intro_months or 0
        price_intro = self.price_intro or self.price_standard
        months_normal = max(0, 6 - months_intro)
        
        cost = (price_intro * months_intro) + (self.price_standard * months_normal) + self.setup_cost + self.shipping_cost
        return cost

class PriceHistory(Base):
    __tablename__ = 'price_history'
    id = Column(Integer, primary_key=True)
    plan_id = Column(Integer, ForeignKey('plans.id'))
    price_point = Column(Float, nullable=False)
    recorded_at = Column(DateTime, default=func.now())
    
    plan = relationship("Plan", back_populates="price_history")

# Database connection
engine = create_engine(config.TIMESCALE_SERVICE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    seed_providers()

def seed_providers():
    session = SessionLocal()
    # Ensure Oister exists
    providers = [
        {"name": "Oister", "network": "3"},
        {"name": "YouSee", "network": "TDC"},
        {"name": "Telenor", "network": "TT"}
    ]
    
    for p_data in providers:
        exists = session.query(Provider).filter(Provider.name == p_data["name"]).first()
        if not exists:
            provider = Provider(name=p_data["name"], network_type=p_data["network"])
            session.add(provider)
            print(f"Seeded provider: {p_data['name']}")
    
    session.commit()
    session.close()
