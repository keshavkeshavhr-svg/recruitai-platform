"""
Document parsing service for PDF and DOCX files.
Extracts text content from resume documents with error handling.
"""

import logging
import re
from pathlib import Path
from typing import Optional, Tuple, List
from io import BytesIO

import PyPDF2
import pdfplumber
from docx import Document

logger = logging.getLogger(__name__)


class DocumentParser:
    """Parse PDF and DOCX documents"""
    
    SUPPORTED_EXTENSIONS = ['.pdf', '.docx']
    
    def __init__(self):
        self.max_file_size_mb = 10
    
    def is_supported(self, filename: str) -> bool:
        """Check if file extension is supported"""
        ext = Path(filename).suffix.lower()
        return ext in self.SUPPORTED_EXTENSIONS
    
    def parse(self, file_path: str) -> Tuple[str, dict]:
        """
        Parse document and extract text.
        
        Args:
            file_path: Path to document file
        
        Returns:
            Tuple of (extracted_text, metadata)
        
        Raises:
            ValueError: If file type unsupported or parsing fails
        """
        path = Path(file_path)
        
        if not path.exists():
            raise ValueError(f"File not found: {file_path}")
        
        # Check file size
        file_size_mb = path.stat().st_size / (1024 * 1024)
        if file_size_mb > self.max_file_size_mb:
            raise ValueError(f"File too large: {file_size_mb:.2f}MB (max: {self.max_file_size_mb}MB)")
        
        ext = path.suffix.lower()
        
        if ext == '.pdf':
            return self._parse_pdf(file_path)
        elif ext == '.docx':
            return self._parse_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    
    def parse_bytes(self, file_bytes: bytes, filename: str) -> Tuple[str, dict]:
        """
        Parse document from bytes.
        
        Args:
            file_bytes: File content as bytes
            filename: Original filename
        
        Returns:
            Tuple of (extracted_text, metadata)
        """
        ext = Path(filename).suffix.lower()
        
        if ext == '.pdf':
            return self._parse_pdf_bytes(file_bytes)
        elif ext == '.docx':
            return self._parse_docx_bytes(file_bytes)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    
    def _parse_pdf(self, file_path: str) -> Tuple[str, dict]:
        """Parse PDF file"""
        try:
            # Try pdfplumber first (better text extraction)
            text = self._parse_pdf_with_pdfplumber(file_path)
            
            if not text or len(text.strip()) < 100:
                # Fallback to PyPDF2
                logger.warning(f"pdfplumber extracted minimal text, trying PyPDF2")
                text = self._parse_pdf_with_pypdf2(file_path)
            
            metadata = {
                'parser': 'pdf',
                'pages': text.count('\f') + 1 if '\f' in text else 1
            }
            
            # Clean text
            text = self._clean_text(text)
            
            if not text or len(text.strip()) < 50:
                raise ValueError("PDF parsing resulted in minimal or no text")
            
            logger.info(f"Successfully parsed PDF: {file_path} ({len(text)} chars)")
            return text, metadata
            
        except Exception as e:
            logger.error(f"Failed to parse PDF {file_path}: {e}")
            raise ValueError(f"PDF parsing failed: {e}")
    
    def _parse_pdf_bytes(self, file_bytes: bytes) -> Tuple[str, dict]:
        """Parse PDF from bytes"""
        try:
            # Try pdfplumber
            text = self._parse_pdf_bytes_with_pdfplumber(file_bytes)
            
            if not text or len(text.strip()) < 100:
                # Fallback to PyPDF2
                text = self._parse_pdf_bytes_with_pypdf2(file_bytes)
            
            metadata = {
                'parser': 'pdf',
                'pages': text.count('\f') + 1 if '\f' in text else 1
            }
            
            text = self._clean_text(text)
            
            if not text or len(text.strip()) < 50:
                raise ValueError("PDF parsing resulted in minimal or no text")
            
            return text, metadata
            
        except Exception as e:
            logger.error(f"Failed to parse PDF bytes: {e}")
            raise ValueError(f"PDF parsing failed: {e}")
    
    def _parse_pdf_with_pdfplumber(self, file_path: str) -> str:
        """Parse PDF using pdfplumber"""
        text_parts = []
        
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                        text_parts.append('\f')  # Page separator
                except Exception as e:
                    logger.warning(f"Failed to extract page {page_num}: {e}")
        
        return '\n'.join(text_parts)
    
    def _parse_pdf_bytes_with_pdfplumber(self, file_bytes: bytes) -> str:
        """Parse PDF bytes using pdfplumber"""
        text_parts = []
        
        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                        text_parts.append('\f')
                except Exception as e:
                    logger.warning(f"Failed to extract page {page_num}: {e}")
        
        return '\n'.join(text_parts)
    
    def _parse_pdf_with_pypdf2(self, file_path: str) -> str:
        """Parse PDF using PyPDF2 (fallback)"""
        text_parts = []
        
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            
            for page_num in range(len(reader.pages)):
                try:
                    page = reader.pages[page_num]
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                        text_parts.append('\f')
                except Exception as e:
                    logger.warning(f"Failed to extract page {page_num + 1}: {e}")
        
        return '\n'.join(text_parts)
    
    def _parse_pdf_bytes_with_pypdf2(self, file_bytes: bytes) -> str:
        """Parse PDF bytes using PyPDF2"""
        text_parts = []
        
        reader = PyPDF2.PdfReader(BytesIO(file_bytes))
        
        for page_num in range(len(reader.pages)):
            try:
                page = reader.pages[page_num]
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
                    text_parts.append('\f')
            except Exception as e:
                logger.warning(f"Failed to extract page {page_num + 1}: {e}")
        
        return '\n'.join(text_parts)
    
    def _parse_docx(self, file_path: str) -> Tuple[str, dict]:
        """Parse DOCX file"""
        try:
            doc = Document(file_path)
            
            text_parts = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = ' | '.join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        text_parts.append(row_text)
            
            text = '\n'.join(text_parts)
            text = self._clean_text(text)
            
            if not text or len(text.strip()) < 50:
                raise ValueError("DOCX parsing resulted in minimal or no text")
            
            metadata = {
                'parser': 'docx',
                'paragraphs': len(doc.paragraphs),
                'tables': len(doc.tables)
            }
            
            logger.info(f"Successfully parsed DOCX: {file_path} ({len(text)} chars)")
            return text, metadata
            
        except Exception as e:
            logger.error(f"Failed to parse DOCX {file_path}: {e}")
            raise ValueError(f"DOCX parsing failed: {e}")
    
    def _parse_docx_bytes(self, file_bytes: bytes) -> Tuple[str, dict]:
        """Parse DOCX from bytes"""
        try:
            doc = Document(BytesIO(file_bytes))
            
            text_parts = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = ' | '.join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        text_parts.append(row_text)
            
            text = '\n'.join(text_parts)
            text = self._clean_text(text)
            
            if not text or len(text.strip()) < 50:
                raise ValueError("DOCX parsing resulted in minimal or no text")
            
            metadata = {
                'parser': 'docx',
                'paragraphs': len(doc.paragraphs),
                'tables': len(doc.tables)
            }
            
            return text, metadata
            
        except Exception as e:
            logger.error(f"Failed to parse DOCX bytes: {e}")
            raise ValueError(f"DOCX parsing failed: {e}")
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        if not text:
            return ""
        
        # Remove multiple spaces
        text = re.sub(r' +', ' ', text)
        
        # Remove multiple newlines (keep max 2)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Remove page break markers if too many
        if text.count('\f') > 20:
            text = text.replace('\f', '\n')
        
        # Normalize whitespace
        text = text.strip()
        
        return text
    
    def extract_sections(self, text: str) -> dict:
        """
        Extract common resume sections from text.
        
        Returns:
            Dictionary with section names as keys and text as values
        """
        sections = {
            'summary': '',
            'skills': '',
            'experience': '',
            'projects': '',
            'education': '',
            'certifications': '',
            'other': ''
        }
        
        # Common section headers (case-insensitive)
        section_patterns = {
            'summary': r'(?:professional\s+)?(?:summary|profile|objective|about\s+me)',
            'skills': r'(?:technical\s+)?(?:skills|competencies|expertise|technologies)',
            'experience': r'(?:work\s+)?(?:experience|employment|professional\s+experience|career\s+history)',
            'projects': r'(?:projects|portfolio|work\s+samples)',
            'education': r'(?:education|academic|qualifications|degrees)',
            'certifications': r'(?:certifications?|licenses?|credentials)',
        }
        
        # Try to split text by sections
        lines = text.split('\n')
        current_section = 'other'
        section_content = {k: [] for k in sections.keys()}
        
        for line in lines:
            line_lower = line.lower().strip()
            
            # Check if line is a section header
            matched = False
            for section_name, pattern in section_patterns.items():
                if re.match(f'^{pattern}\\s*:?\\s*$', line_lower):
                    current_section = section_name
                    matched = True
                    break
            
            if not matched and line.strip():
                section_content[current_section].append(line)
        
        # Join content
        for section_name, content in section_content.items():
            sections[section_name] = '\n'.join(content).strip()
        
        return sections
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Split text into overlapping chunks for embedding.
        
        Args:
            text: Text to chunk
            chunk_size: Approximate chunk size in characters
            overlap: Overlap between chunks
        
        Returns:
            List of text chunks
        """
        if not text:
            return []
        
        # Split by paragraphs first
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        chunks = []
        current_chunk = []
        current_size = 0
        
        for para in paragraphs:
            para_size = len(para)
            
            # If paragraph itself is larger than chunk_size, split it
            if para_size > chunk_size:
                # Add current chunk if not empty
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                    current_chunk = []
                    current_size = 0
                
                # Split large paragraph by sentences
                sentences = re.split(r'(?<=[.!?])\s+', para)
                temp_chunk = []
                temp_size = 0
                
                for sent in sentences:
                    if temp_size + len(sent) > chunk_size and temp_chunk:
                        chunks.append(' '.join(temp_chunk))
                        # Keep last sentence for overlap
                        temp_chunk = [temp_chunk[-1]] if temp_chunk else []
                        temp_size = len(temp_chunk[0]) if temp_chunk else 0
                    
                    temp_chunk.append(sent)
                    temp_size += len(sent)
                
                if temp_chunk:
                    chunks.append(' '.join(temp_chunk))
            
            # If adding this paragraph exceeds chunk_size, start new chunk
            elif current_size + para_size > chunk_size and current_chunk:
                chunks.append('\n\n'.join(current_chunk))
                
                # Keep last paragraph for overlap if it's not too large
                if overlap > 0 and current_chunk:
                    last_para = current_chunk[-1]
                    if len(last_para) <= overlap:
                        current_chunk = [last_para, para]
                        current_size = len(last_para) + para_size
                    else:
                        current_chunk = [para]
                        current_size = para_size
                else:
                    current_chunk = [para]
                    current_size = para_size
            else:
                current_chunk.append(para)
                current_size += para_size
        
        # Add remaining chunk
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))
        
        return chunks


# Global parser instance
_parser: Optional[DocumentParser] = None


def get_parser() -> DocumentParser:
    """Get global parser instance"""
    global _parser
    if _parser is None:
        _parser = DocumentParser()
    return _parser
