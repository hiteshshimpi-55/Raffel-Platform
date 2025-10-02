import os
import logging
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from typing import Optional

class PDFTicketGenerator:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
    def generate_ticket_pdf(self, participant: dict, filename: str = None) -> str:
        """Generate a PDF ticket for a participant"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ticket_{participant['ticket_id']}_{timestamp}.pdf"
        
        # Create tickets directory if it doesn't exist
        tickets_dir = os.path.join(self.config.STATIC_DIR, 'tickets')
        os.makedirs(tickets_dir, exist_ok=True)
        
        filepath = os.path.join(tickets_dir, filename)
        
        try:
            # Create PDF document
            doc = SimpleDocTemplate(filepath, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
            
            # Get styles
            styles = getSampleStyleSheet()
            
            # Create custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                alignment=TA_CENTER,
                textColor=colors.darkgreen
            )
            
            ticket_style = ParagraphStyle(
                'TicketStyle',
                parent=styles['Heading2'],
                fontSize=36,
                spaceAfter=20,
                alignment=TA_CENTER,
                textColor=colors.darkblue,
                fontName='Helvetica-Bold'
            )
            
            info_style = ParagraphStyle(
                'InfoStyle',
                parent=styles['Normal'],
                fontSize=12,
                spaceAfter=12,
                alignment=TA_LEFT
            )
            
            # Build the PDF content
            story = []
            
            # Title
            story.append(Paragraph(f"🎉 {self.config.RAFFLE_NAME}", title_style))
            story.append(Spacer(1, 20))
            
            # Ticket ID (large and prominent)
            story.append(Paragraph("RAFFLE TICKET", ticket_style))
            story.append(Paragraph(f"#{participant['ticket_id']}", ticket_style))
            story.append(Spacer(1, 30))
            
            # Participant information
            info_data = [
                ['Participant Name:', participant.get('name', 'Anonymous')],
                ['Email:', participant.get('email', 'N/A')],
                ['Phone:', participant.get('phone', 'N/A')],
                ['Entry Time:', datetime.fromisoformat(participant['entry_time']).strftime('%B %d, %Y at %I:%M %p')],
                ['Ticket ID:', participant['ticket_id']]
            ]
            
            # Create table for participant info
            info_table = Table(info_data, colWidths=[2*inch, 3*inch])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (1, 0), (1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(info_table)
            story.append(Spacer(1, 30))
            
            # Instructions
            instructions = [
                "📧 Keep this email as your official raffle ticket",
                "⏰ Winners are selected manually by the admin",
                "🔔 You'll receive a notification before winner selection",
                "🏆 If you win, you'll receive a congratulations email",
                "🚫 Each ticket can only win once"
            ]
            
            for instruction in instructions:
                story.append(Paragraph(instruction, info_style))
            
            story.append(Spacer(1, 30))
            
            # Footer
            footer_style = ParagraphStyle(
                'FooterStyle',
                parent=styles['Normal'],
                fontSize=10,
                alignment=TA_CENTER,
                textColor=colors.grey
            )
            
            story.append(Paragraph("This is your official raffle ticket. Please keep it safe!", footer_style))
            story.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", footer_style))
            
            # Build PDF
            doc.build(story)
            
            self.logger.info(f"PDF ticket generated: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error generating PDF ticket: {e}")
            return None
    
    def get_ticket_pdf_path(self, participant: dict) -> str:
        """Get the file path for a participant's ticket PDF"""
        filename = f"ticket_{participant['ticket_id']}.pdf"
        return os.path.join(self.config.STATIC_DIR, 'tickets', filename)
    
    def ticket_exists(self, participant: dict) -> bool:
        """Check if a ticket PDF already exists for the participant"""
        filepath = self.get_ticket_pdf_path(participant)
        return os.path.exists(filepath)
