from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, func

from app.models.base import Base


class CategoryKeyword(Base):
    __tablename__ = "category_keywords"

    id = Column(Integer, primary_key=True)
    keyword = Column(String(100), nullable=False)
    category_l1 = Column(String(150), nullable=False)
    prioridad_regla = Column(Integer, nullable=False, default=100, index=True)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
