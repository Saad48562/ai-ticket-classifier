"""Pydantic models for ticket classification and RAG responses."""
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class TicketCategory(str, Enum):
    HARDWARE = "hardware"
    SOFTWARE = "software"
    NETWORK = "network"
    ACCESS = "access"
    EMAIL = "email"
    PRINTER = "printer"
    VPN = "vpn"
    APPLICATION = "application"
    DATABASE = "database"
    SECURITY = "security"
    OTHER = "other"


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TicketInput(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    subject: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10, max_length=5000)
    user_id: Optional[str] = None
    asset_tag: Optional[str] = None


class SOPChunk(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    content: str
    source_file: str
    chunk_index: int
    similarity_score: float


class ClassificationResult(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    category: TicketCategory
    confidence: float = Field(..., ge=0.0, le=1.0)
    priority: TicketPriority
    reasoning: str


class RAGResult(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    relevant_chunks: list[SOPChunk] = []
    summary: str
    sources: list[str] = []


class TicketResponse(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    ticket_id: str
    subject: str
    classification: ClassificationResult
    rag_result: RAGResult
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processing_time_ms: float


class HealthResponse(BaseModel):
    status: str = "healthy"
    version: str
    bedrock_available: bool
    sops_loaded: int