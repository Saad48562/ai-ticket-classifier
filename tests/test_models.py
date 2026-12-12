"""Tests for Pydantic models."""
from datetime import datetime

import pytest

from app.models.ticket import (
    ClassificationResult,
    HealthResponse,
    RAGResult,
    SOPChunk,
    TicketCategory,
    TicketInput,
    TicketPriority,
    TicketResponse,
)


class TestTicketModels:
    """Test Pydantic model validation and serialization."""

    def test_ticket_input_valid(self):
        """Test valid ticket input."""
        ticket = TicketInput(
            subject="Laptop screen flickering",
            description="My Dell Latitude screen flickers randomly. External monitor works fine.",
            user_id="EMP-12345",
            asset_tag="LT-2024-0156"
        )
        assert ticket.subject == "Laptop screen flickering"
        assert ticket.user_id == "EMP-12345"

    def test_ticket_input_minimal(self):
        """Test ticket input with only required fields."""
        ticket = TicketInput(
            subject="Test subject",
            description="Test description with enough characters"
        )
        assert ticket.subject == "Test subject"
        assert ticket.user_id is None
        assert ticket.asset_tag is None

    def test_ticket_input_validation_short_subject(self):
        """Test validation rejects too-short subject."""
        with pytest.raises(ValueError):
            TicketInput(subject="Hi", description="Valid description here")

    def test_ticket_input_validation_short_description(self):
        """Test validation rejects too-short description."""
        with pytest.raises(ValueError):
            TicketInput(subject="Valid Subject", description="Short")

    def test_ticket_category_enum(self):
        """Test TicketCategory enum values."""
        assert TicketCategory.HARDWARE.value == "hardware"
        assert TicketCategory.SOFTWARE.value == "software"
        assert TicketCategory.NETWORK.value == "network"
        assert TicketCategory.OTHER.value == "other"

    def test_ticket_priority_enum(self):
        """Test TicketPriority enum values."""
        assert TicketPriority.LOW.value == "low"
        assert TicketPriority.MEDIUM.value == "medium"
        assert TicketPriority.HIGH.value == "high"
        assert TicketPriority.CRITICAL.value == "critical"

    def test_classification_result(self):
        """Test ClassificationResult model."""
        result = ClassificationResult(
            category=TicketCategory.HARDWARE,
            confidence=0.92,
            priority=TicketPriority.HIGH,
            reasoning="Screen flickering with working external monitor indicates panel issue"
        )
        assert result.category == TicketCategory.HARDWARE
        assert result.confidence == 0.92
        assert result.priority == TicketPriority.HIGH

    def test_classification_result_confidence_bounds(self):
        """Test confidence bounds validation."""
        with pytest.raises(ValueError):
            ClassificationResult(
                category=TicketCategory.HARDWARE,
                confidence=1.5,  # > 1.0
                priority=TicketPriority.HIGH,
                reasoning="Test"
            )

        with pytest.raises(ValueError):
            ClassificationResult(
                category=TicketCategory.HARDWARE,
                confidence=-0.1,  # < 0.0
                priority=TicketPriority.HIGH,
                reasoning="Test"
            )

    def test_sop_chunk(self):
        """Test SOPChunk model."""
        chunk = SOPChunk(
            content="1. Check cable connections\n2. Update drivers",
            source_file="sop-hardware.md",
            chunk_index=0,
            similarity_score=0.87
        )
        assert chunk.source_file == "sop-hardware.md"
        assert chunk.similarity_score == 0.87

    def test_rag_result(self):
        """Test RAGResult model."""
        chunks = [
            SOPChunk(content="Step 1...", source_file="sop-hardware.md", chunk_index=0, similarity_score=0.9),
            SOPChunk(content="Step 2...", source_file="sop-hardware.md", chunk_index=1, similarity_score=0.8),
        ]
        result = RAGResult(
            relevant_chunks=chunks,
            summary="Check cables, update drivers, run diagnostics",
            sources=["sop-hardware.md"]
        )
        assert len(result.relevant_chunks) == 2
        assert "sop-hardware.md" in result.sources

    def test_ticket_response(self):
        """Test TicketResponse model."""
        classification = ClassificationResult(
            category=TicketCategory.HARDWARE,
            confidence=0.92,
            priority=TicketPriority.HIGH,
            reasoning="Panel issue"
        )
        rag_result = RAGResult(
            relevant_chunks=[],
            summary="Replace panel",
            sources=[]
        )
        response = TicketResponse(
            ticket_id="abc12345",
            subject="Laptop screen flickering",
            classification=classification,
            rag_result=rag_result,
            processing_time_ms=1250.5
        )
        assert response.ticket_id == "abc12345"
        assert response.processing_time_ms == 1250.5
        assert isinstance(response.created_at, datetime)

    def test_health_response(self):
        """Test HealthResponse model."""
        health = HealthResponse(
            status="healthy",
            version="0.1.0",
            bedrock_available=True,
            sops_loaded=150
        )
        assert health.status == "healthy"
        assert health.bedrock_available is True
        assert health.sops_loaded == 150


if __name__ == "__main__":
    pytest.main([__file__, "-v"])