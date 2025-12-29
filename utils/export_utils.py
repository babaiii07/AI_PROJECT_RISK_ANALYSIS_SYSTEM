"""
Export Utilities Module
Handles export of reports to PDF, DOCX, and PPTX formats.
"""

import json
from typing import Dict, Any, Optional
from datetime import datetime
from io import BytesIO

try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
    from reportlab.lib import colors
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False


def export_to_pdf(report: Dict[str, Any], filename: Optional[str] = None) -> BytesIO:
    """
    Export report to PDF format.
    
    Args:
        report: Report dictionary
        filename: Optional filename (not used, returns BytesIO)
        
    Returns:
        BytesIO: PDF file as bytes
    """
    if not PDF_AVAILABLE:
        raise ImportError("reportlab is not installed. Install it with: pip install reportlab")
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#667eea'),
        spaceAfter=30,
        alignment=1  # Center
    )
    story.append(Paragraph("AI Project Risk Management Report", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Executive Summary
    story.append(Paragraph("Executive Summary", styles['Heading2']))
    exec_summary = report.get("Executive Summary", {})
    story.append(Paragraph(f"<b>Project Domain:</b> {exec_summary.get('project_domain', 'N/A')}", styles['Normal']))
    story.append(Paragraph(f"<b>Generated At:</b> {exec_summary.get('generated_at', 'N/A')}", styles['Normal']))
    story.append(Paragraph(f"<b>Overall Assessment:</b> {exec_summary.get('overall_assessment', 'N/A')}", styles['Normal']))
    
    key_findings = exec_summary.get('key_findings', [])
    if key_findings:
        story.append(Spacer(1, 0.1*inch))
        story.append(Paragraph("<b>Key Findings:</b>", styles['Normal']))
        for finding in key_findings:
            story.append(Paragraph(f"• {finding}", styles['Normal']))
    
    story.append(PageBreak())
    
    # Risk Breakdown
    story.append(Paragraph("Risk Breakdown", styles['Heading2']))
    risk_breakdown = report.get("Risk Breakdown", {})
    overall_score = risk_breakdown.get("overall_risk_score", 0)
    story.append(Paragraph(f"<b>Overall Risk Score:</b> {overall_score:.1f}/100", styles['Normal']))
    story.append(Paragraph(f"<b>Risk Level:</b> {risk_breakdown.get('risk_level', 'Unknown')}", styles['Normal']))
    
    story.append(PageBreak())
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer


def export_to_docx(report: Dict[str, Any], filename: Optional[str] = None) -> BytesIO:
    """
    Export report to DOCX format.
    
    Args:
        report: Report dictionary
        filename: Optional filename (not used, returns BytesIO)
        
    Returns:
        BytesIO: DOCX file as bytes
    """
    if not DOCX_AVAILABLE:
        raise ImportError("python-docx is not installed. Install it with: pip install python-docx")
    
    doc = Document()
    
    # Title
    title = doc.add_heading('AI Project Risk Management Report', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Executive Summary
    doc.add_heading('Executive Summary', level=1)
    exec_summary = report.get("Executive Summary", {})
    doc.add_paragraph(f"Project Domain: {exec_summary.get('project_domain', 'N/A')}")
    doc.add_paragraph(f"Generated At: {exec_summary.get('generated_at', 'N/A')}")
    doc.add_paragraph(f"Overall Assessment: {exec_summary.get('overall_assessment', 'N/A')}")
    
    key_findings = exec_summary.get('key_findings', [])
    if key_findings:
        doc.add_paragraph("Key Findings:")
        for finding in key_findings:
            doc.add_paragraph(finding, style='List Bullet')
    
    # Risk Breakdown
    doc.add_heading('Risk Breakdown', level=1)
    risk_breakdown = report.get("Risk Breakdown", {})
    overall_score = risk_breakdown.get("overall_risk_score", 0)
    doc.add_paragraph(f"Overall Risk Score: {overall_score:.1f}/100")
    doc.add_paragraph(f"Risk Level: {risk_breakdown.get('risk_level', 'Unknown')}")
    
    # Save to BytesIO
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


def export_to_pptx(report: Dict[str, Any], filename: Optional[str] = None) -> BytesIO:
    """
    Export report to PPTX format.
    
    Args:
        report: Report dictionary
        filename: Optional filename (not used, returns BytesIO)
        
    Returns:
        BytesIO: PPTX file as bytes
    """
    if not PPTX_AVAILABLE:
        raise ImportError("python-pptx is not installed. Install it with: pip install python-pptx")
    
    prs = Presentation()
    
    # Title slide
    title_slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(title_slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "AI Project Risk Management Report"
    exec_summary = report.get("Executive Summary", {})
    subtitle.text = f"Project: {exec_summary.get('project_domain', 'N/A')}"
    
    # Executive Summary slide
    bullet_slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(bullet_slide_layout)
    shapes = slide.shapes
    
    title_shape = shapes.title
    body_shape = shapes.placeholders[1]
    
    title_shape.text = "Executive Summary"
    tf = body_shape.text_frame
    tf.text = exec_summary.get('overall_assessment', 'N/A')
    
    key_findings = exec_summary.get('key_findings', [])
    for finding in key_findings[:5]:  # Limit to 5 findings
        p = tf.add_paragraph()
        p.text = finding
        p.level = 1
    
    # Risk Breakdown slide
    slide = prs.slides.add_slide(bullet_slide_layout)
    shapes = slide.shapes
    title_shape = shapes.title
    body_shape = shapes.placeholders[1]
    
    title_shape.text = "Risk Breakdown"
    tf = body_shape.text_frame
    risk_breakdown = report.get("Risk Breakdown", {})
    overall_score = risk_breakdown.get("overall_risk_score", 0)
    tf.text = f"Overall Risk Score: {overall_score:.1f}/100"
    
    p = tf.add_paragraph()
    p.text = f"Risk Level: {risk_breakdown.get('risk_level', 'Unknown')}"
    p.level = 1
    
    # Save to BytesIO
    buffer = BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    return buffer

