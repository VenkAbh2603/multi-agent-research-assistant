"""Utility functions for the Multi-Agent Research Assistant."""

import os
from datetime import datetime
from typing import Optional

import markdown2
from fpdf import FPDF

from config import OUTPUT_DIR


def markdown_to_pdf(markdown_content: str, topic: str) -> str:
    """Convert Markdown content to PDF and save to output directory.
    
    Args:
        markdown_content: The Markdown content to convert.
        topic: The research topic (used for filename).
        
    Returns:
        The filepath where the PDF was saved.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Generate timestamped filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
    safe_topic = safe_topic.replace(' ', '_')[:50]
    filename = f"research_{safe_topic}_{timestamp}.pdf"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    # Replace Unicode characters with ASCII equivalents
    def replace_unicode(text):
        """Replace common Unicode characters with ASCII equivalents."""
        replacements = {
            '—': '-',  # em dash
            '–': '-',  # en dash
            '"': '"',  # left double quote
            '"': '"',  # right double quote
            ''': "'",  # left single quote
            ''': "'",  # right single quote
            '…': '...',  # ellipsis
            '•': '-',  # bullet
            '©': '(c)',  # copyright
            '®': '(r)',  # registered
            '™': '(tm)',  # trademark
            '°': 'deg',  # degree
            '±': '+/-',  # plus minus
            '×': 'x',  # multiplication
            '÷': '/',  # division
            '≤': '<=',  # less than or equal
            '≥': '>=',  # greater than or equal
            '≠': '!=',  # not equal
            '→': '->',  # right arrow
            '←': '<-',  # left arrow
            '↑': '^',  # up arrow
            '↓': 'v',  # down arrow
        }
        for unicode_char, ascii_char in replacements.items():
            text = text.replace(unicode_char, ascii_char)
        return text
    
    # Apply Unicode replacement to the entire content
    markdown_content = replace_unicode(markdown_content)
    
    # Create PDF
    pdf = FPDF()
    pdf.add_page()
    
    # Set margins
    pdf.set_left_margin(15)
    pdf.set_right_margin(15)
    pdf.set_top_margin(15)
    pdf.set_bottom_margin(15)
    
    # Set font (FPDF has built-in fonts)
    pdf.set_font("Arial", size=12)
    
    # Simple markdown to text conversion for PDF
    lines = markdown_content.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            pdf.ln(5)  # Add spacing for empty lines
            continue
        
        # Check if we need a new page
        if pdf.get_y() > 270:  # Near bottom of page
            pdf.add_page()
        
        # Handle headers
        if line.startswith('# '):
            pdf.set_font("Arial", 'B', 16)
            pdf.multi_cell(0, 10, line[2:].strip())
            pdf.ln(5)
            pdf.set_font("Arial", size=12)
        elif line.startswith('## '):
            pdf.set_font("Arial", 'B', 14)
            pdf.multi_cell(0, 8, line[3:].strip())
            pdf.ln(3)
            pdf.set_font("Arial", size=12)
        elif line.startswith('### '):
            pdf.set_font("Arial", 'B', 12)
            pdf.multi_cell(0, 7, line[4:].strip())
            pdf.ln(2)
            pdf.set_font("Arial", size=12)
        # Handle horizontal rules
        elif line.startswith('---'):
            pdf.ln(5)
            pdf.line(15, pdf.get_y(), 195, pdf.get_y())
            pdf.ln(5)
        # Handle bullet points
        elif line.startswith('- ') or line.startswith('* '):
            pdf.cell(10, 7, '-', ln=0)  # Use hyphen instead of bullet character
            pdf.multi_cell(0, 7, line[2:].strip())
        # Handle numbered lists
        elif line[0].isdigit() and line[1] == '.':
            pdf.cell(10, 7, line[0:2], ln=0)
            pdf.multi_cell(0, 7, line[3:].strip())
        # Regular text
        else:
            # Remove markdown formatting
            clean_line = line.replace('**', '').replace('*', '').replace('`', '')
            # Split long lines to prevent overflow
            if len(clean_line) > 100:
                words = clean_line.split()
                current_line = ""
                for word in words:
                    if len(current_line + " " + word) > 100:
                        pdf.multi_cell(0, 7, current_line)
                        current_line = word
                    else:
                        current_line += " " + word if current_line else word
                if current_line:
                    pdf.multi_cell(0, 7, current_line)
            else:
                pdf.multi_cell(0, 7, clean_line)
    
    pdf.output(filepath)
    
    return filepath


def save_markdown_report(markdown_content: str, topic: str) -> str:
    """Save Markdown report to output directory.
    
    Args:
        markdown_content: The Markdown content to save.
        topic: The research topic (used for filename).
        
    Returns:
        The filepath where the report was saved.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
    safe_topic = safe_topic.replace(' ', '_')[:50]
    filename = f"research_{safe_topic}_{timestamp}.md"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    
    return filepath
