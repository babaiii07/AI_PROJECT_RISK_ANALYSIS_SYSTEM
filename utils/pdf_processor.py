"""
PDF Processing Module
Handles PDF file text extraction for project domain input.
"""

import PyPDF2
from typing import Optional
import io


def extract_text_from_pdf(pdf_file) -> Optional[str]:
    """
    Extract text content from a PDF file.
    
    Args:
        pdf_file: PDF file object (from Streamlit file uploader)
        
    Returns:
        Optional[str]: Extracted text from PDF, or None if extraction fails
    """
    try:
        # Read PDF file
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        # Extract text from all pages
        text_parts = []
        for page_num, page in enumerate(pdf_reader.pages):
            try:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            except Exception as e:
                # Skip pages that can't be extracted
                continue
        
        if not text_parts:
            return None
        
        # Combine all pages
        full_text = "\n\n".join(text_parts)
        
        # Clean up text (remove excessive whitespace)
        full_text = " ".join(full_text.split())
        
        return full_text.strip()
    
    except Exception as e:
        raise Exception(f"Error extracting text from PDF: {str(e)}")


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> Optional[str]:
    """
    Extract text content from PDF bytes.
    
    Args:
        pdf_bytes: PDF file as bytes
        
    Returns:
        Optional[str]: Extracted text from PDF, or None if extraction fails
    """
    try:
        pdf_file = io.BytesIO(pdf_bytes)
        return extract_text_from_pdf(pdf_file)
    except Exception as e:
        raise Exception(f"Error extracting text from PDF bytes: {str(e)}")

