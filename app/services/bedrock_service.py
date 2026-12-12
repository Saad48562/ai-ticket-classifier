"""AWS Bedrock service for ticket classification and embeddings."""
import json
import logging
import time

import boto3
import botocore.exceptions
import numpy as np
from botocore.config import Config

from app.core.config import settings
from app.models.ticket import ClassificationResult, TicketCategory, TicketPriority

logger = logging.getLogger(__name__)


class BedrockService:
    def __init__(self):
        self._client: boto3.client | None = None

    @property
    def client(self) -> boto3.client:
        if self._client is None:
            self._client = boto3.client(
                "bedrock-runtime",
                region_name=settings.aws_region,
                config=Config(
                    retries={"max_attempts": 3, "mode": "adaptive"},
                    read_timeout=30,
                    connect_timeout=10,
                ),
            )
        return self._client

    def is_available(self) -> bool:
        """Check if Bedrock is available by verifying credentials and client access."""
        try:
            # Check if AWS credentials exist before attempting client operations
            session = boto3.Session()
            credentials = session.get_credentials()
            if not credentials or not credentials.access_key:
                return False
            _ = self.client
            return True
        except (boto3.exceptions.Boto3Error, botocore.exceptions.BotoCoreError) as e:
            logger.warning(f"Bedrock client not available: {e}")
            return False

    def classify_ticket(self, subject: str, description: str) -> ClassificationResult:
        prompt = self._build_classification_prompt(subject, description)

        if not self.is_available():
            return self._fallback_classification(subject, description)

        try:
            start = time.perf_counter()
            response = self.client.invoke_model(
                modelId=settings.bedrock_model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 500,
                    "temperature": 0.1,
                    "messages": [{"role": "user", "content": prompt}],
                }),
                contentType="application/json",
                accept="application/json",
            )
            elapsed_ms = (time.perf_counter() - start) * 1000

            result = json.loads(response["body"].read())
            content = result["content"][0]["text"]
            logger.info(f"Bedrock classification took {elapsed_ms:.0f}ms")
            return self._parse_classification_response(content)

        except (boto3.exceptions.Boto3Error, botocore.exceptions.BotoCoreError, json.JSONDecodeError, KeyError, ConnectionError) as e:
            logger.error(f"Bedrock classification failed: {e}")
            return self._fallback_classification(subject, description)

    def get_embeddings(self, texts: list[str]) -> np.ndarray:
        if not self.is_available():
            raise ConnectionError("Bedrock not available")

        embeddings = []
        for text in texts:
            response = self.client.invoke_model(
                modelId=settings.bedrock_embedding_model_id,
                body=json.dumps({"inputText": text}),
                contentType="application/json",
                accept="application/json",
            )
            result = json.loads(response["body"].read())
            embeddings.append(result["embedding"])
        return np.array(embeddings, dtype=np.float32)

    def _build_classification_prompt(self, subject: str, description: str) -> str:
        categories = ", ".join([c.value for c in TicketCategory])
        priorities = ", ".join([p.value for p in TicketPriority])
        return f"""You are an expert IT support ticket classifier. Analyze the ticket and classify it into exactly one category and one priority.

Categories: {categories}
Priorities: {priorities}

Ticket:
Subject: {subject}
Description: {description}

Respond with ONLY a valid JSON object:
{{
  "category": "one_of_the_categories_above",
  "confidence": 0.0_to_1.0,
  "priority": "one_of_the_priorities_above",
  "reasoning": "Brief explanation of why this category and priority were chosen"
}}"""

    def _parse_classification_response(self, content: str) -> ClassificationResult:
        try:
            json_str = content.strip()
            if json_str.startswith("```"):
                json_str = json_str.split("```")[1]
                json_str = json_str.removeprefix("json")
            json_str = json_str.strip()
            data = json.loads(json_str)

            return ClassificationResult(
                category=TicketCategory(data["category"]),
                confidence=float(data["confidence"]),
                priority=TicketPriority(data["priority"]),
                reasoning=data["reasoning"],
            )
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            logger.error(f"Failed to parse classification response: {e}")
            raise ValueError(f"Invalid classification response: {content}")

    def _fallback_classification(self, subject: str, description: str) -> ClassificationResult:
        text = f"{subject} {description}".lower()

        category_keywords = {
            TicketCategory.HARDWARE: ["laptop", "desktop", "monitor", "keyboard", "mouse", "hardware", "device", "screen"],
            TicketCategory.SOFTWARE: ["software", "application", "app", "install", "update", "crash", "error", "bug"],
            TicketCategory.NETWORK: ["wifi", "wireless", "network", "internet", "connection", "ip", "dns", "dhcp", "vlan", "5ghz", "2.4ghz", "disconnect", "signal"],
            TicketCategory.ACCESS: ["access", "permission", "login", "password", "account", "locked", "ad", "active directory"],
            TicketCategory.EMAIL: ["email", "outlook", "mail", "exchange", "smtp", "inbox", "send", "receive"],
            TicketCategory.PRINTER: ["printer", "print", "toner", "paper jam", "printing"],
            TicketCategory.VPN: ["vpn", "remote", "connect", "tunnel", "cisco anyconnect"],
            TicketCategory.APPLICATION: ["application", "system", "portal", "erp", "crm", "sap", "odoo"],
            TicketCategory.DATABASE: ["database", "sql", "query", "table", "data", "db"],
            TicketCategory.SECURITY: ["security", "virus", "malware", "phishing", "suspicious", "breach", "firewall"],
        }

        matched_category = TicketCategory.OTHER
        max_matches = 0
        for cat, keywords in category_keywords.items():
            matches = sum(1 for kw in keywords if kw in text)
            if matches > max_matches:
                max_matches = matches
                matched_category = cat

        priority = TicketPriority.MEDIUM
        if any(kw in text for kw in ["critical", "down", "outage", "production", "emergency"]):
            priority = TicketPriority.CRITICAL
        elif any(kw in text for kw in ["urgent", "high", "important", "asap", "soon"]):
            priority = TicketPriority.HIGH
        elif any(kw in text for kw in ["low", "minor", "cosmetic", "whenever"]):
            priority = TicketPriority.LOW

        confidence = min(0.5 + (max_matches * 0.1), 0.75)
        return ClassificationResult(
            category=matched_category,
            confidence=confidence,
            priority=priority,
            reasoning=f"Rule-based fallback: matched {max_matches} keywords for {matched_category.value}",
        )


bedrock_service = BedrockService()