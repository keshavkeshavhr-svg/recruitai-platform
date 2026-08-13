"""
Tests for document parser service.
"""

import pytest
from app.services.parser import DocumentParser


def test_parser_initialization():
    """Test parser initializes correctly"""
    parser = DocumentParser()
    assert parser is not None
    assert parser.max_file_size_mb == 10


def test_supported_extensions():
    """Test file extension validation"""
    parser = DocumentParser()
    
    assert parser.is_supported("resume.pdf")
    assert parser.is_supported("resume.docx")
    assert parser.is_supported("RESUME.PDF")  # Case insensitive
    
    assert not parser.is_supported("resume.txt")
    assert not parser.is_supported("resume.jpg")


def test_text_cleaning():
    """Test text cleaning function"""
    parser = DocumentParser()
    
    # Multiple spaces
    text = "Hello    world"
    cleaned = parser._clean_text(text)
    assert "    " not in cleaned
    
    # Multiple newlines
    text = "Line1\n\n\n\nLine2"
    cleaned = parser._clean_text(text)
    assert "\n\n\n" not in cleaned


def test_chunk_text():
    """Test text chunking"""
    parser = DocumentParser()
    
    text = "This is a test paragraph.\n\nThis is another paragraph.\n\nAnd one more."
    chunks = parser.chunk_text(text, chunk_size=50, overlap=10)
    
    assert len(chunks) > 0
    assert all(isinstance(chunk, str) for chunk in chunks)


def test_section_extraction():
    """Test resume section extraction"""
    parser = DocumentParser()
    
    text = """
    SKILLS
    Python, Java, SQL
    
    EXPERIENCE
    Software Engineer at TechCorp
    """
    
    sections = parser.extract_sections(text)
    
    assert 'skills' in sections
    assert 'experience' in sections
    assert 'Python' in sections['skills'] or 'Python' in sections['other']
