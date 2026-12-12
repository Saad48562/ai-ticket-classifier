"""FastAPI routes for ticket classification and RAG."""
import logging
import time
import uuid

from fastapi import APIRouter, HTTPException, status

from app.core.config import settings
from app.models.ticket import (
    ClassificationResult,
    HealthResponse,
    RAGResult,
    TicketInput,
    TicketResponse,
)
from app.services.bedrock_service import bedrock_service
from app.services.rag_service import rag_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["tickets"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    bedrock_ok = bedrock_service.is_available()
    sops_count = len(rag_service._chunks) if rag_service._loaded else 0

    return HealthResponse(
        status="healthy" if bedrock_ok else "degraded",
        version=settings.app_version,
        bedrock_available=bedrock_ok,
        sops_loaded=sops_count,
    )


@router.post("/classify", response_model=TicketResponse, status_code=status.HTTP_200_OK)
async def classify_ticket(ticket: TicketInput) -> TicketResponse:
    start_time = time.perf_counter()

    try:
        logger.info(f"Classifying ticket: {ticket.subject[:50]}...")
        classification = bedrock_service.classify_ticket(ticket.subject, ticket.description)

        query = f"{ticket.subject}. {ticket.description}"
        rag_result = rag_service.retrieve(query)

        processing_time_ms = (time.perf_counter() - start_time) * 1000

        response = TicketResponse(
            ticket_id=str(uuid.uuid4())[:8],
            subject=ticket.subject,
            classification=classification,
            rag_result=rag_result,
            processing_time_ms=processing_time_ms,
        )

        logger.info(
            f"Ticket classified as {classification.category} "
            f"(confidence: {classification.confidence:.2f}) in {processing_time_ms:.0f}ms"
        )

        return response

    except (ValueError, RuntimeError, ConnectionError) as e:
        logger.error(f"Ticket classification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Classification failed: {e!s}",
        )


@router.post("/classify-only", response_model=ClassificationResult)
async def classify_only(ticket: TicketInput) -> ClassificationResult:
    try:
        return bedrock_service.classify_ticket(ticket.subject, ticket.description)
    except (ValueError, RuntimeError, ConnectionError) as e:
        logger.error(f"Classification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post("/rag-search", response_model=RAGResult)
async def rag_search(query: str, top_k: int = 3, threshold: float = 0.7) -> RAGResult:
    try:
        return rag_service.retrieve(query, top_k=top_k, threshold=threshold)
    except (ValueError, RuntimeError, ConnectionError) as e:
        logger.error(f"RAG search failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/categories")
async def get_categories() -> dict:
    from app.models.ticket import TicketCategory, TicketPriority

    return {
        "categories": [c.value for c in TicketCategory],
        "priorities": [p.value for p in TicketPriority],
    }
