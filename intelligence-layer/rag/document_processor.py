"""
Document Processing and Chunking

Smart document chunking strategies for optimal RAG performance:
- Semantic similarity-based chunking
- Overlapping chunks for context preservation
- Metadata extraction
- Chunk quality scoring

Author: Cappy Intelligence Layer
Version: 1.0
"""

import re
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class DocumentChunk:
    """Container for a document chunk"""
    content: str
    chunk_id: str
    document_id: str
    start_idx: int
    end_idx: int
    metadata: Dict[str, Any]
    quality_score: float = 0.0


class DocumentProcessor:
    """Smart document chunking and processing"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize document processor.

        Args:
            config: Optional configuration
        """
        self.config = config or {}

        # Chunking parameters
        self.chunk_size = self.config.get('chunk_size', 512)
        self.chunk_overlap = self.config.get('chunk_overlap', 50)
        self.min_chunk_size = self.config.get('min_chunk_size', 100)

        logger.info(
            f"DocumentProcessor initialized "
            f"(chunk_size={self.chunk_size}, overlap={self.chunk_overlap})"
        )

    def process_document(
        self,
        document: str,
        document_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[DocumentChunk]:
        """
        Process document into chunks with metadata.

        Args:
            document: Raw document text
            document_id: Unique document identifier
            metadata: Optional document-level metadata

        Returns:
            List of document chunks
        """
        if not document or not document.strip():
            return []

        metadata = metadata or {}

        # Clean document
        cleaned = self._clean_text(document)

        # Extract document-level metadata
        doc_metadata = self.extract_metadata(cleaned)
        doc_metadata.update(metadata)

        # Choose chunking strategy based on document structure
        if self._has_clear_sections(cleaned):
            chunks = self._chunk_by_sections(cleaned, document_id, doc_metadata)
        else:
            chunks = self.create_overlapping_chunks(cleaned, document_id, doc_metadata)

        # Score chunk quality
        for chunk in chunks:
            chunk.quality_score = self._score_chunk_quality(chunk.content)

        logger.info(f"Processed document {document_id} into {len(chunks)} chunks")

        return chunks

    def chunk_by_semantic_similarity(
        self,
        document: str,
        document_id: str,
        max_chunk_size: int = 512
    ) -> List[DocumentChunk]:
        """
        Split document at semantic boundaries (experimental).

        Args:
            document: Document text
            document_id: Document identifier
            max_chunk_size: Maximum characters per chunk

        Returns:
            List of semantically-bounded chunks
        """
        # Split into sentences
        sentences = self._split_sentences(document)

        chunks = []
        current_chunk = []
        current_size = 0
        chunk_idx = 0

        for i, sentence in enumerate(sentences):
            sentence_len = len(sentence)

            # If adding this sentence exceeds max size, create new chunk
            if current_size + sentence_len > max_chunk_size and current_chunk:
                chunk_text = ' '.join(current_chunk)
                chunks.append(
                    DocumentChunk(
                        content=chunk_text,
                        chunk_id=f"{document_id}_chunk_{chunk_idx}",
                        document_id=document_id,
                        start_idx=0,  # Would need to track in production
                        end_idx=len(chunk_text),
                        metadata={'chunk_method': 'semantic'},
                        quality_score=0.0
                    )
                )
                chunk_idx += 1
                current_chunk = [sentence]
                current_size = sentence_len
            else:
                current_chunk.append(sentence)
                current_size += sentence_len

        # Add final chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append(
                DocumentChunk(
                    content=chunk_text,
                    chunk_id=f"{document_id}_chunk_{chunk_idx}",
                    document_id=document_id,
                    start_idx=0,
                    end_idx=len(chunk_text),
                    metadata={'chunk_method': 'semantic'},
                    quality_score=0.0
                )
            )

        return chunks

    def create_overlapping_chunks(
        self,
        document: str,
        document_id: str,
        metadata: Optional[Dict[str, Any]] = None,
        chunk_size: Optional[int] = None,
        overlap: Optional[int] = None
    ) -> List[DocumentChunk]:
        """
        Create overlapping chunks for context preservation.

        Args:
            document: Document text
            document_id: Document identifier
            metadata: Optional metadata
            chunk_size: Optional chunk size (uses config default if None)
            overlap: Optional overlap size (uses config default if None)

        Returns:
            List of overlapping chunks
        """
        chunk_size = chunk_size or self.chunk_size
        overlap = overlap or self.chunk_overlap
        metadata = metadata or {}

        if not document:
            return []

        chunks = []
        doc_length = len(document)
        chunk_idx = 0

        # Create overlapping windows
        start = 0
        while start < doc_length:
            end = min(start + chunk_size, doc_length)

            # Find good break points (sentence boundaries)
            if end < doc_length:
                # Look for sentence end within next 50 chars
                search_end = min(end + 50, doc_length)
                sentence_end = self._find_sentence_boundary(
                    document[end:search_end]
                )
                if sentence_end > 0:
                    end = end + sentence_end

            chunk_text = document[start:end].strip()

            # Skip very small chunks
            if len(chunk_text) >= self.min_chunk_size:
                chunk = DocumentChunk(
                    content=chunk_text,
                    chunk_id=f"{document_id}_chunk_{chunk_idx}",
                    document_id=document_id,
                    start_idx=start,
                    end_idx=end,
                    metadata={
                        **metadata,
                        'chunk_method': 'overlapping',
                        'chunk_index': chunk_idx,
                        'total_chunks': 0  # Will update after
                    }
                )
                chunks.append(chunk)
                chunk_idx += 1

            # Move to next chunk with overlap
            start = end - overlap if end < doc_length else doc_length

        # Update total chunks count
        for chunk in chunks:
            chunk.metadata['total_chunks'] = len(chunks)

        return chunks

    def extract_metadata(self, text: str) -> Dict[str, Any]:
        """
        Extract structured metadata from text.

        Args:
            text: Document text

        Returns:
            Extracted metadata dict
        """
        metadata = {
            'processed_at': datetime.now().isoformat(),
            'char_count': len(text),
            'word_count': len(text.split()),
            'has_questions': '?' in text,
            'has_code': self._detect_code(text),
            'language': 'en',  # Placeholder - would use language detection
        }

        # Extract headers/titles
        headers = self._extract_headers(text)
        if headers:
            metadata['headers'] = headers

        # Extract dates
        dates = self._extract_dates(text)
        if dates:
            metadata['dates'] = dates

        # Extract URLs
        urls = self._extract_urls(text)
        if urls:
            metadata['urls'] = urls

        return metadata

    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text.

        Args:
            text: Raw text

        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove control characters
        text = ''.join(char for char in text if char.isprintable() or char in '\n\t')

        return text.strip()

    def _has_clear_sections(self, text: str) -> bool:
        """
        Check if document has clear section markers.

        Args:
            text: Document text

        Returns:
            True if sections detected
        """
        # Look for markdown headers or numbered sections
        patterns = [
            r'^#{1,6}\s+',  # Markdown headers
            r'^\d+\.\s+[A-Z]',  # Numbered sections
            r'^[A-Z][A-Z\s]+:',  # ALL CAPS headers
        ]

        for pattern in patterns:
            if re.search(pattern, text, re.MULTILINE):
                return True

        return False

    def _chunk_by_sections(
        self,
        text: str,
        document_id: str,
        metadata: Dict[str, Any]
    ) -> List[DocumentChunk]:
        """
        Chunk document by detected sections.

        Args:
            text: Document text
            document_id: Document identifier
            metadata: Document metadata

        Returns:
            List of section-based chunks
        """
        # Split by markdown headers or similar
        sections = re.split(r'\n(?=#{1,6}\s+|\d+\.\s+[A-Z])', text)

        chunks = []
        for idx, section in enumerate(sections):
            section = section.strip()
            if len(section) >= self.min_chunk_size:
                # Extract section title
                title_match = re.match(r'(#{1,6}\s+|^\d+\.\s+)(.+?)(?:\n|$)', section)
                section_title = title_match.group(2).strip() if title_match else None

                chunk = DocumentChunk(
                    content=section,
                    chunk_id=f"{document_id}_section_{idx}",
                    document_id=document_id,
                    start_idx=0,
                    end_idx=len(section),
                    metadata={
                        **metadata,
                        'chunk_method': 'section',
                        'section_index': idx,
                        'section_title': section_title
                    }
                )
                chunks.append(chunk)

        return chunks

    def _split_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences.

        Args:
            text: Input text

        Returns:
            List of sentences
        """
        # Simple sentence splitting (could use spaCy for better results)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]

    def _find_sentence_boundary(self, text: str) -> int:
        """
        Find the nearest sentence boundary in text.

        Args:
            text: Text to search

        Returns:
            Index of boundary, or 0 if not found
        """
        for match in re.finditer(r'[.!?]\s+', text):
            return match.end()
        return 0

    def _score_chunk_quality(self, text: str) -> float:
        """
        Score chunk quality (0-1).

        Considers:
        - Length appropriateness
        - Completeness (ends with sentence boundary)
        - Information density

        Args:
            text: Chunk text

        Returns:
            Quality score (0-1)
        """
        score = 0.0

        # Length score (prefer chunks near optimal size)
        length = len(text)
        optimal_length = self.chunk_size * 0.8
        length_ratio = min(length, optimal_length) / optimal_length
        score += 0.3 * length_ratio

        # Completeness score (ends with sentence boundary)
        if text.rstrip().endswith(('.', '!', '?')):
            score += 0.3

        # Information density (words per character)
        words = len(text.split())
        density = words / length if length > 0 else 0
        # Typical density is around 0.15-0.2 words/char
        density_score = min(density / 0.18, 1.0)
        score += 0.2 * density_score

        # Has meaningful content (not just whitespace/formatting)
        if re.search(r'[a-zA-Z]{3,}', text):  # At least one 3+ letter word
            score += 0.2

        return min(score, 1.0)

    def _extract_headers(self, text: str) -> List[str]:
        """Extract headers/titles from text"""
        headers = []

        # Markdown headers
        for match in re.finditer(r'^#{1,6}\s+(.+)$', text, re.MULTILINE):
            headers.append(match.group(1).strip())

        # ALL CAPS headers
        for match in re.finditer(r'^([A-Z][A-Z\s]{2,}):?$', text, re.MULTILINE):
            headers.append(match.group(1).strip())

        return headers[:10]  # Limit to first 10

    def _extract_dates(self, text: str) -> List[str]:
        """Extract dates from text"""
        date_pattern = r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b'
        dates = re.findall(date_pattern, text, re.IGNORECASE)
        return dates[:5]  # Limit to first 5

    def _extract_urls(self, text: str) -> List[str]:
        """Extract URLs from text"""
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, text)
        return urls[:10]  # Limit to first 10

    def _detect_code(self, text: str) -> bool:
        """Detect if text contains code"""
        code_indicators = [
            r'```',  # Code blocks
            r'def\s+\w+\(',  # Python functions
            r'function\s+\w+\(',  # JavaScript functions
            r'class\s+\w+',  # Class definitions
            r'import\s+\w+',  # Import statements
        ]

        for pattern in code_indicators:
            if re.search(pattern, text):
                return True

        return False


def create_document_processor(config: Optional[Dict[str, Any]] = None) -> DocumentProcessor:
    """
    Factory function to create document processor.

    Args:
        config: Optional configuration

    Returns:
        Configured DocumentProcessor instance
    """
    return DocumentProcessor(config)
