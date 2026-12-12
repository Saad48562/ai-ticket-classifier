"""Tests for RAG service (unit tests with mocking)."""
import pytest
from unittest.mock import Mock, patch, MagicMock
import numpy as np
from pathlib import Path
import tempfile

from app.services.rag_service import RAGService
from app.models.ticket import SOPChunk, RAGResult


@pytest.fixture
def service():
    return RAGService()


@pytest.fixture
def temp_sops_dir():
    """Create temporary directory with sample SOP files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)

        # Create sample SOP files with enough content for chunking
        (tmp_path / "sop-hardware.md").write_text(
            "# Hardware SOP\n\n## Laptop Display Issues\n\n"
            "When a laptop display flickers or shows artifacts, follow these steps:\n"
            "1. Check all cable connections between the laptop and any external monitors or docks.\n"
            "2. Update graphics drivers to the latest version from the manufacturer website.\n"
            "3. Run built-in hardware diagnostics from BIOS or vendor utility.\n"
            "4. Test with an external monitor - if external works but internal doesn't, the issue is likely the internal panel or cable.\n"
            "5. Check for loose display cable by gently adjusting the screen hinge.\n"
            "6. If the issue persists, schedule a panel replacement through hardware support.\n\n"
            "## Keyboard and Mouse Issues\n\n"
            "For unresponsive keyboards or mice:\n"
            "1. Try a different USB port or Bluetooth pairing.\n"
            "2. Replace batteries for wireless devices.\n"
            "3. Check Device Manager for driver errors and reinstall if needed.\n"
            "4. Test with a known working peripheral to isolate the issue.",
            encoding="utf-8"
        )

        (tmp_path / "sop-network.md").write_text(
            "# Network SOP\n\n## WiFi Troubleshooting\n\n"
            "When a laptop cannot connect to WiFi or has intermittent connectivity:\n"
            "1. Check signal strength - move closer to the access point if signal is weak.\n"
            "2. Update WiFi driver to the latest version from the vendor support site.\n"
            "3. Disable power saving mode on the wireless adapter in Device Manager.\n"
            "4. Change roaming aggressiveness setting to Medium or High for better handoff.\n"
            "5. Forget the network and reconnect with fresh credentials.\n"
            "6. Check if other devices can connect - if not, the issue may be the access point.\n"
            "7. Reset network stack with netsh winsock reset and netsh int ip reset.\n\n"
            "## VPN Connection Issues\n\n"
            "For VPN connectivity problems:\n"
            "1. Verify internet connection works without VPN.\n"
            "2. Check VPN client version and update if needed.\n"
            "3. Verify certificate is not expired - renew if necessary.\n"
            "4. Try different VPN server or protocol (TCP vs UDP).\n"
            "5. Check firewall and antivirus are not blocking VPN traffic.",
            encoding="utf-8"
        )

        yield tmp_path


class TestRAGService:
    """Test RAGService loading, chunking, and retrieval."""

    def test_load_sops_creates_chunks(self, service, temp_sops_dir):
        """Test that SOPs are loaded and chunked correctly."""
        count = service.load_sops(temp_sops_dir)
        assert count > 0
        assert len(service._chunks) == count
        assert service._loaded is True

    def test_load_sops_empty_directory(self, service):
        """Test loading from empty directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            count = service.load_sops(Path(tmpdir))
            assert count == 0
            assert len(service._chunks) == 0

    def test_load_sops_nonexistent_directory(self, service):
        """Test loading from nonexistent directory."""
        count = service.load_sops(Path("/nonexistent/path"))
        assert count == 0

    def test_chunk_text_splits_correctly(self, service):
        """Test text chunking with overlap."""
        text = " ".join([f"word{i}" for i in range(1000)])  # ~5000 chars
        chunks = service._chunk_text(text, "test.md", chunk_size=100, overlap=20)

        assert len(chunks) > 1
        assert all(isinstance(c, SOPChunk) for c in chunks)
        assert all(c.source_file == "test.md" for c in chunks)
        assert chunks[0].chunk_index == 0
        assert chunks[1].chunk_index == 1

    def test_chunk_text_skips_small_chunks(self, service):
        """Test that very small chunks are skipped."""
        text = "Short text"
        chunks = service._chunk_text(text, "test.md", chunk_size=100, overlap=20)
        assert len(chunks) == 0

    def test_retrieve_returns_empty_when_no_sops(self, service):
        """Test retrieval returns empty result when no SOPs loaded."""
        result = service.retrieve("test query")
        assert isinstance(result, RAGResult)
        assert len(result.relevant_chunks) == 0
        assert "No SOP knowledge base" in result.summary

    def test_retrieve_finds_relevant_chunks(self, service, temp_sops_dir):
        """Test semantic search finds relevant chunks."""
        service.load_sops(temp_sops_dir)

        # Query about laptop display - use lower threshold to match
        result = service.retrieve("laptop screen flickering external monitor works", threshold=0.3)
        assert len(result.relevant_chunks) > 0
        # Should find hardware SOP chunks
        sources = [c.source_file for c in result.relevant_chunks]
        assert any("hardware" in s for s in sources)

    def test_retrieve_respects_threshold(self, service, temp_sops_dir):
        """Test similarity threshold filtering."""
        service.load_sops(temp_sops_dir)

        # High threshold should return fewer results
        result_high = service.retrieve("laptop screen", threshold=0.9)
        result_low = service.retrieve("laptop screen", threshold=0.3)

        assert len(result_high.relevant_chunks) <= len(result_low.relevant_chunks)

    def test_retrieve_respects_top_k(self, service, temp_sops_dir):
        """Test top_k limit."""
        service.load_sops(temp_sops_dir)

        result = service.retrieve("wifi", top_k=1)
        assert len(result.relevant_chunks) <= 1

    def test_synthesize_summary_fallback(self, service, temp_sops_dir):
        """Test summary synthesis without Bedrock."""
        service.load_sops(temp_sops_dir)

        # Mock _embedder attribute directly since embedder is a property
        mock_embedder = Mock()
        mock_embedder.encode.return_value = np.array([[0.1] * 384, [0.2] * 384])
        service._embedder = mock_embedder

        result = service.retrieve("test query")
        assert isinstance(result.summary, str)
        assert len(result.summary) > 0


class TestRAGServiceIntegration:
    """Integration tests requiring sentence-transformers model."""

    def test_embedder_loads(self):
        """Test that local embedder can be loaded."""
        service = RAGService()
        embedder = service.embedder
        assert embedder is not None
        # Test encoding
        embeddings = embedder.encode(["test query"], convert_to_numpy=True)
        assert embeddings.shape == (1, 384)  # all-MiniLM-L6-v2 dimension

    def test_local_embeddings_generation(self, temp_sops_dir):
        """Test local embedding generation path."""
        service = RAGService()
        service.load_sops(temp_sops_dir)
        assert service._embeddings is not None
        assert service._embeddings.shape[0] == len(service._chunks)
        assert service._embeddings.shape[1] == 384


if __name__ == "__main__":
    pytest.main([__file__, "-v"])