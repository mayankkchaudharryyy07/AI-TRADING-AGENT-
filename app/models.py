"""SQLAlchemy models matching Prisma schema."""
import enum
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from app.db import Base


class ToolCallType(str, enum.Enum):
    CREATE_POSITION = "CREATE_POSITION"
    CLOSE_POSITION = "CLOSE_POSITION"


class Models(Base):
    __tablename__ = "Models"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, unique=True, nullable=False, index=True)
    openRoutermodelName = Column(String, nullable=False)
    lighterApiKey = Column(String, nullable=False)
    invocationCount = Column(Integer, default=0)
    accountIndex = Column(String, nullable=False)
    invocations = relationship("Invocations", back_populates="model")
    portfolioSize = relationship("PortfolioSize", back_populates="model")


class Invocations(Base):
    __tablename__ = "Invocations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    modelId = Column(String, ForeignKey("Models.id"), nullable=False, index=True)
    response = Column(Text, nullable=False, default="")
    createdAt = Column(DateTime, default=datetime.utcnow)
    updatedAt = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    model = relationship("Models", back_populates="invocations")
    toolCalls = relationship("ToolCalls", back_populates="invocation")


class ToolCalls(Base):
    __tablename__ = "ToolCalls"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    invocationId = Column(String, ForeignKey("Invocations.id"), nullable=False, index=True)
    toolCallType = Column(Enum(ToolCallType), nullable=False)
    metadata = Column(Text, nullable=False, default="")
    createdAt = Column(DateTime, default=datetime.utcnow)
    updatedAt = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    invocation = relationship("Invocations", back_populates="toolCalls")


class PortfolioSize(Base):
    __tablename__ = "PortfolioSize"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    modelId = Column(String, ForeignKey("Models.id"), nullable=False, index=True)
    netPortfolio = Column(String, nullable=False)
    createdAt = Column(DateTime, default=datetime.utcnow)
    updatedAt = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    model = relationship("Models", back_populates="portfolioSize")
