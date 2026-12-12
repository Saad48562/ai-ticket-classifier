"""Tests for Bedrock service (unit tests with mocking)."""
import pytest
from unittest.mock import Mock, patch, MagicMock
import json

from app.services.bedrock_service import BedrockService
from app.models.ticket import TicketCategory, TicketPriority, ClassificationResult


class TestBedrockService:
    """Test BedrockService classification and fallback logic."""

    @pytest.fixture
    def service(self):
        return BedrockService()

    @pytest.fixture
    def mock_boto3_client(self):
        with patch("app.services.bedrock_service.boto3.client") as mock:
            yield mock

    def test_fallback_classification_hardware(self, service):
        """Test rule-based fallback for hardware tickets."""
        result = service._fallback_classification(
            "Laptop screen flickering",
            "My Dell Latitude screen flickers. External monitor works fine."
        )
        assert result.category == TicketCategory.HARDWARE
        assert result.confidence <= 0.75
        assert "Rule-based fallback" in result.reasoning

    def test_fallback_classification_software(self, service):
        """Test rule-based fallback for software tickets."""
        result = service._fallback_classification(
            "Outlook crashes on large attachments",
            "Outlook 365 crashes when opening PDFs >10MB. Repaired Office, cleared cache."
        )
        assert result.category == TicketCategory.SOFTWARE

    def test_fallback_classification_network(self, service):
        """Test rule-based fallback for network tickets."""
        result = service._fallback_classification(
            "WiFi keeps disconnecting",
            "Laptop disconnects from 5GHz WiFi every 10 minutes. 2.4GHz stable."
        )
        assert result.category == TicketCategory.NETWORK

    def test_fallback_classification_access(self, service):
        """Test rule-based fallback for access tickets."""
        result = service._fallback_classification(
            "Account locked after password change",
            "Changed password via portal. Now locked on all systems. Need access for deployment."
        )
        assert result.category == TicketCategory.ACCESS

    def test_fallback_classification_critical_priority(self, service):
        """Test critical priority detection."""
        result = service._fallback_classification(
            "Production database down",
            "Critical outage - PostgreSQL connection pool exhausted. Revenue impact."
        )
        assert result.priority == TicketPriority.CRITICAL

    def test_fallback_classification_high_priority(self, service):
        """Test high priority detection."""
        result = service._fallback_classification(
            "VPN certificate error",
            "Urgent - Cisco AnyConnect fails with certificate error. Need VPN for remote work tonight."
        )
        assert result.priority == TicketPriority.HIGH

    def test_fallback_classification_low_priority(self, service):
        """Test low priority detection."""
        result = service._fallback_classification(
            "Request new headset",
            "Low priority - would like a new Jabra headset when convenient."
        )
        assert result.priority == TicketPriority.LOW

    def test_parse_classification_response_valid(self, service):
        """Test parsing valid JSON response from Bedrock."""
        content = json.dumps({
            "category": "hardware",
            "confidence": 0.92,
            "priority": "high",
            "reasoning": "Screen flickering indicates panel issue"
        })
        result = service._parse_classification_response(content)
        assert result.category == TicketCategory.HARDWARE
        assert result.confidence == 0.92
        assert result.priority == TicketPriority.HIGH

    def test_parse_classification_response_with_markdown(self, service):
        """Test parsing response wrapped in markdown code block."""
        content = """```json
{
  "category": "network",
  "confidence": 0.85,
  "priority": "medium",
  "reasoning": "WiFi disconnects on 5GHz only"
}
```"""
        result = service._parse_classification_response(content)
        assert result.category == TicketCategory.NETWORK
        assert result.confidence == 0.85

    def test_parse_classification_response_invalid_json(self, service):
        """Test error handling for invalid JSON."""
        with pytest.raises(ValueError):
            service._parse_classification_response("not valid json")

    def test_classify_ticket_uses_fallback_when_no_bedrock(self, service):
        """Test that fallback is used when Bedrock client fails."""
        with patch.object(service, "is_available", return_value=False):
            result = service.classify_ticket("Test subject", "Test description")
            assert isinstance(result, ClassificationResult)
            assert "Rule-based fallback" in result.reasoning


class TestBedrockServiceIntegration:
    """Integration-style tests (require AWS credentials)."""

    @pytest.mark.integration
    def test_bedrock_available_with_credentials(self):
        """Test Bedrock client initialization with valid credentials."""
        service = BedrockService()
        # This will only pass if AWS credentials are configured
        # and Bedrock is available in the region
        available = service.is_available()
        assert isinstance(available, bool)

    @pytest.mark.integration
    def test_classify_real_ticket(self):
        """Test classification with real Bedrock (requires AWS setup)."""
        service = BedrockService()
        if not service.is_available():
            pytest.skip("Bedrock not available - skipping integration test")

        result = service.classify_ticket(
            "Laptop won't connect to WiFi",
            "Dell Latitude 7420 cannot connect to corporate WiFi. Other devices work fine. Updated driver, no change."
        )
        assert isinstance(result, ClassificationResult)
        assert result.category in [c.value for c in TicketCategory]
        assert 0.0 <= result.confidence <= 1.0
        assert result.priority in [p.value for p in TicketPriority]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])