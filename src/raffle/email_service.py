import logging
from typing import Dict, List, Optional, Any
import resend
import os
from datetime import datetime, timezone
import base64
import pytz
from .template_loader import EmailTemplateLoader

class EmailService:
    def __init__(self, config):
        self.config = config
        resend.api_key = config.RESEND_API_KEY
        self.from_email = config.FROM_EMAIL
        self.from_name = config.FROM_NAME
        
        # Set up logging
        self.logger = logging.getLogger(__name__)
        
        # Set up template loader
        templates_dir = os.path.join(config.BASE_DIR, 'templates', 'emails')
        self.template_loader = EmailTemplateLoader(templates_dir)
        
        # Import PDF ticket generator
        try:
            from .pdf_ticket_generator import PDFTicketGenerator
            self.pdf_generator = PDFTicketGenerator(config)
        except ImportError:
            self.logger.warning("PDF ticket generator not available")
            self.pdf_generator = None
        
        # Logo path for email headers
        self.logo_path = os.path.join(config.BASE_DIR, 'static', 'assets', 'header12.png')
        
        # San Francisco timezone
        self.sf_timezone = pytz.timezone('America/Los_Angeles')
    
    def _format_timestamp_sf(self, timestamp_str: str) -> str:
        """Format timestamp string to San Francisco timezone"""
        try:
            # Parse the ISO timestamp
            dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            
            # Convert to San Francisco timezone
            sf_dt = dt.astimezone(self.sf_timezone)
            
            # Format for display
            return sf_dt.strftime('%B %d, %Y at %I:%M %p %Z')
        except Exception as e:
            self.logger.error(f"Error formatting timestamp {timestamp_str}: {e}")
            # Fallback to original formatting
            return datetime.fromisoformat(timestamp_str).strftime('%B %d, %Y at %I:%M %p')
    
    def _create_attachment(self, file_path: str) -> Dict[str, str]:
        """Create an attachment for Resend email"""
        if not os.path.exists(file_path):
            self.logger.warning(f"File not found: {file_path}")
            return None
            
        with open(file_path, 'rb') as f:
            data = f.read()
            encoded_data = base64.b64encode(data).decode()
        
        # Determine file type based on extension
        file_extension = os.path.splitext(file_path)[1].lower()
        if file_extension == '.png':
            file_type = 'image/png'
        elif file_extension == '.jpg' or file_extension == '.jpeg':
            file_type = 'image/jpeg'
        elif file_extension == '.gif':
            file_type = 'image/gif'
        elif file_extension == '.pdf':
            file_type = 'application/pdf'
        else:
            file_type = 'application/octet-stream'  # default
        
        return {
            'filename': os.path.basename(file_path),
            'content': encoded_data,
            'type': file_type
        }
    
    def _create_embedded_image(self, image_path: str, content_id: str) -> Dict[str, str]:
        """Create an embedded image for Resend email"""
        if not os.path.exists(image_path):
            self.logger.warning(f"Image file not found: {image_path}")
            return None
            
        with open(image_path, 'rb') as f:
            data = f.read()
            encoded_data = base64.b64encode(data).decode()
        
        # Determine file type based on extension
        file_extension = os.path.splitext(image_path)[1].lower()
        if file_extension == '.png':
            file_type = 'image/png'
        elif file_extension == '.jpg' or file_extension == '.jpeg':
            file_type = 'image/jpeg'
        elif file_extension == '.gif':
            file_type = 'image/gif'
        else:
            file_type = 'image/png'  # default
        
        return {
            'filename': os.path.basename(image_path),
            'content': encoded_data,
            'type': file_type,
            'content_id': content_id
        }
        
    def send_email(self, to_email: str, subject: str, html_content: str, plain_text_content: str = None, attachments: List[str] = None) -> bool:
        """Send an email using Resend"""
        try:
            # Prepare email data with display name
            from_address = f'"{self.from_name}" <{self.from_email}>'
            email_data = {
                "from": from_address,
                "to": [to_email],
                "subject": subject,
                "html": html_content
            }
            
            # Add plain text content if provided
            if plain_text_content:
                email_data["text"] = plain_text_content
            
            # Prepare attachments and embedded images separately
            email_attachments = []
            
            # Add other attachments if provided
            if attachments:
                for attachment_path in attachments:
                    attachment = self._create_attachment(attachment_path)
                    if attachment:
                        email_attachments.append(attachment)
            
            # Add attachments to email data if any
            if email_attachments:
                email_data["attachments"] = email_attachments
            
            
            # Send email using Resend
            response = resend.Emails.send(email_data)
            
            if response and response.get('id'):
                self.logger.info(f"Email sent successfully to {to_email} - ID: {response['id']}")
                return True
            else:
                self.logger.error(f"Failed to send email to {to_email} - Response: {response}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error sending email to {to_email}: {e}")
            return False
    
    def send_ticket_confirmation(self, participant: Dict[str, Any]) -> bool:
        """Send raffle ticket confirmation email with PDF ticket"""
        subject = "🎟️ Your Flexprice Raffle Ticket is Confirmed!"
        
        
        # Prepare template context
        context = {
            'participant_name': participant.get('name', 'Participant'),
            'ticket_id': participant['ticket_id'],
            'entry_time_formatted': self._format_timestamp_sf(participant['entry_time'])
        }
        
        # Render templates
        html_content = self.template_loader.render_html_template('ticket_confirmation', context)
        plain_text = self.template_loader.render_text_template('ticket_confirmation', context)
        
        return self.send_email(
            to_email=participant['email'],
            subject=subject,
            html_content=html_content,
            plain_text_content=plain_text,
            attachments=[]
        )
    
    def send_winner_notification(self, eligible_count: int) -> bool:
        """Send notification before winner selection"""
        # This would typically go to admins or be broadcast
        # For now, we'll log it
        self.logger.info(f"Winner selection notification: {eligible_count} eligible participants")
        return True
    
    def send_winner_announcement(self, winner: Dict[str, Any]) -> bool:
        """Send congratulations email to winner"""
        subject = f"🎉 Congratulations, You Won the {self.config.RAFFLE_NAME}!"
        
        # Prepare template context
        context = {
            'participant_name': winner.get('name', 'Winner'),
            'ticket_id': winner['ticket_id'],
            'win_time_formatted': self._format_timestamp_sf(winner.get('win_time', winner['entry_time']))
        }
        
        # Render templates
        html_content = self.template_loader.render_html_template('winner_announcement', context)
        plain_text = self.template_loader.render_text_template('winner_announcement', context)
        
        return self.send_email(
            to_email=winner['email'],
            subject=subject,
            html_content=html_content,
            plain_text_content=plain_text
        )
    
    def send_bulk_notifications(self, participants: List[Dict[str, Any]], subject: str, content: str) -> Dict[str, Any]:
        """Send bulk notifications (for pre-winner alerts)"""
        results = {'success': 0, 'failed': 0, 'errors': []}
        
        for participant in participants:
            try:
                # Prepare template context for winner notification
                context = {
                    'participant_name': participant.get('name', 'Participant'),
                    'minutes_before': self.config.NOTIFICATION_MINUTES_BEFORE
                }
                
                # Render templates
                html_content = self.template_loader.render_html_template('winner_notification', context)
                plain_text = self.template_loader.render_text_template('winner_notification', context)
                
                success = self.send_email(
                    to_email=participant['email'],
                    subject=subject,
                    html_content=html_content,
                    plain_text_content=plain_text
                )
                if success:
                    results['success'] += 1
                else:
                    results['failed'] += 1
            except Exception as e:
                results['failed'] += 1
                results['errors'].append(f"{participant['email']}: {str(e)}")
        
        self.logger.info(f"Bulk email results: {results['success']} sent, {results['failed']} failed")
        return results
