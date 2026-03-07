from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, relationship
from pgvector.sqlalchemy import Vector

Base = declarative_base()
VECTOR_DIM = 768  # Gemini text-embedding-004


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="user")
    created_at = Column(DateTime, default=datetime.utcnow)

    documents = relationship(
        "Document",
        back_populates="owner",
    )
    messages = relationship("ChatMessage", back_populates="user")


class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    filename = Column(String(512), nullable=False)
    content_type = Column(String(128), nullable=False)
    path = Column(String(1024), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    # pending, indexing, done, failed
    index_status = Column(String(20), default="pending")
    page_count = Column(Integer, nullable=True)
    index_error = Column(Text, nullable=True)  # last error if failed

    owner = relationship("User", back_populates="documents")
    chunks = relationship("Chunk", back_populates="document")


class Chunk(Base):
    __tablename__ = "chunks"
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    page_range = Column(String(50), nullable=True)
    text = Column(Text, nullable=False)
    embedding = Column(Text, nullable=True)  # JSON-encoded list for backward compat
    embedding_vector = Column(
        Vector(VECTOR_DIM),
        nullable=True,
    )  # pgvector similarity search

    document = relationship("Document", back_populates="chunks")


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="messages")
