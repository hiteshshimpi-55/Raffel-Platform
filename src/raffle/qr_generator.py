import qrcode
import os
import logging
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
from typing import Optional

# Try to import advanced styling features, fall back to basic if not available
try:
    from qrcode.image.styledpil import StyledPilImage
    from qrcode.image.styles.moduledrawers import RoundedModuleDrawer, SquareModuleDrawer
    from qrcode.image.styles.colorfills import SolidFillColorMask
    ADVANCED_STYLING = True
except ImportError:
    ADVANCED_STYLING = False

class QRCodeGenerator:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
    def generate_basic_qr(self, form_url: str = None, filename: str = None) -> str:
        """Generate a basic QR code for the Google Form"""
        url = form_url or self.config.GOOGLE_FORM_URL
        
        if not url:
            raise ValueError("No Google Form URL provided")
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"raffle_qr_basic_{timestamp}.png"
        
        filepath = os.path.join(self.config.STATIC_DIR, 'qr_codes', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        try:
            # Create QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(url)
            qr.make(fit=True)
            
            # Create image
            img = qr.make_image(fill_color="black", back_color="white")
            img.save(filepath)
            
            self.logger.info(f"Basic QR code generated: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error generating basic QR code: {e}")
            return None
    
    def generate_styled_qr(self, form_url: str = None, filename: str = None) -> str:
        """Generate a styled QR code with rounded corners and colors"""
        url = form_url or self.config.GOOGLE_FORM_URL
        
        if not url:
            raise ValueError("No Google Form URL provided")
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"raffle_qr_styled_{timestamp}.png"
        
        filepath = os.path.join(self.config.STATIC_DIR, 'qr_codes', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        try:
            # Create QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=10,
                border=4,
            )
            qr.add_data(url)
            qr.make(fit=True)
            
            # Create styled image with advanced features if available
            if ADVANCED_STYLING:
                try:
                    img = qr.make_image(
                        image_factory=StyledPilImage,
                        module_drawer=RoundedModuleDrawer(),
                        color_mask=SolidFillColorMask(
                            back_color=(255, 255, 255),  # White background
                            front_color=(34, 139, 34)    # Forest Green
                        )
                    )
                except Exception as styling_error:
                    self.logger.warning(f"Advanced styling failed, using basic: {styling_error}")
                    img = qr.make_image(fill_color="forestgreen", back_color="white")
            else:
                # Fallback to basic styling with colors
                img = qr.make_image(fill_color="forestgreen", back_color="white")
            
            img.save(filepath)
            self.logger.info(f"Styled QR code generated: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error generating styled QR code: {e}")
            return None
    
    def generate_branded_qr(self, form_url: str = None, filename: str = None, 
                           title: str = None, subtitle: str = None) -> str:
        """Generate a branded QR code with title, subtitle, and instructions"""
        url = form_url or self.config.GOOGLE_FORM_URL
        title = title or self.config.RAFFLE_NAME
        subtitle = subtitle or "Scan to Enter the Raffle!"
        
        if not url:
            raise ValueError("No Google Form URL provided")
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"raffle_qr_branded_{timestamp}.png"
        
        filepath = os.path.join(self.config.STATIC_DIR, 'qr_codes', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        try:
            # Create QR code
            qr = qrcode.QRCode(
                version=3,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=8,
                border=2,
            )
            qr.add_data(url)
            qr.make(fit=True)
            
            # Create QR code image with styling if available
            if ADVANCED_STYLING:
                try:
                    qr_img = qr.make_image(
                        image_factory=StyledPilImage,
                        module_drawer=RoundedModuleDrawer(),
                        color_mask=SolidFillColorMask(
                            back_color=(255, 255, 255),
                            front_color=(34, 139, 34)
                        )
                    )
                except Exception as styling_error:
                    self.logger.warning(f"Advanced styling failed, using basic: {styling_error}")
                    qr_img = qr.make_image(fill_color="forestgreen", back_color="white")
            else:
                qr_img = qr.make_image(fill_color="forestgreen", back_color="white")
            
            # Create larger canvas for branding
            canvas_width = 500
            canvas_height = 600
            canvas = Image.new('RGB', (canvas_width, canvas_height), 'white')
            
            # Calculate QR code position (centered)
            qr_size = qr_img.size[0]
            qr_x = (canvas_width - qr_size) // 2
            qr_y = 120  # Leave space for title
            
            # Paste QR code
            canvas.paste(qr_img, (qr_x, qr_y))
            
            # Add text
            draw = ImageDraw.Draw(canvas)
            
            # Try to load a font, fallback to default if not available
            try:
                title_font = ImageFont.truetype("arial.ttf", 28)
                subtitle_font = ImageFont.truetype("arial.ttf", 18)
                instruction_font = ImageFont.truetype("arial.ttf", 14)
            except OSError:
                try:
                    title_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 28)
                    subtitle_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 18)
                    instruction_font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 14)
                except OSError:
                    title_font = ImageFont.load_default()
                    subtitle_font = ImageFont.load_default()
                    instruction_font = ImageFont.load_default()
            
            # Add title
            title_bbox = draw.textbbox((0, 0), title, font=title_font)
            title_width = title_bbox[2] - title_bbox[0]
            title_x = (canvas_width - title_width) // 2
            draw.text((title_x, 30), title, fill='black', font=title_font)
            
            # Add subtitle
            subtitle_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
            subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
            subtitle_x = (canvas_width - subtitle_width) // 2
            draw.text((subtitle_x, 70), subtitle, fill='gray', font=subtitle_font)
            
            # Add instructions
            instructions = [
                "1. Point your camera at the QR code",
                "2. Tap the notification that appears",
                "3. Fill out the form completely",
                "4. Check your email for confirmation"
            ]
            
            instruction_y = qr_y + qr_size + 30
            for instruction in instructions:
                instruction_bbox = draw.textbbox((0, 0), instruction, font=instruction_font)
                instruction_width = instruction_bbox[2] - instruction_bbox[0]
                instruction_x = (canvas_width - instruction_width) // 2
                draw.text((instruction_x, instruction_y), instruction, fill='darkgray', font=instruction_font)
                instruction_y += 25
            
            # Save the final image
            canvas.save(filepath, 'PNG')
            self.logger.info(f"Branded QR code generated: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error generating branded QR code: {e}")
            return None
    
    def generate_all_formats(self, form_url: str = None) -> dict:
        """Generate all QR code formats"""
        url = form_url or self.config.GOOGLE_FORM_URL
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        results = {}
        
        # Generate basic QR code
        try:
            basic_path = self.generate_basic_qr(url, f"basic_{timestamp}.png")
            results['basic'] = basic_path
        except Exception as e:
            self.logger.error(f"Failed to generate basic QR code: {e}")
            results['basic'] = None
        
        # Generate styled QR code
        try:
            styled_path = self.generate_styled_qr(url, f"styled_{timestamp}.png")
            results['styled'] = styled_path
        except Exception as e:
            self.logger.error(f"Failed to generate styled QR code: {e}")
            results['styled'] = None
        
        # Generate branded QR code
        try:
            branded_path = self.generate_branded_qr(url, f"branded_{timestamp}.png")
            results['branded'] = branded_path
        except Exception as e:
            self.logger.error(f"Failed to generate branded QR code: {e}")
            results['branded'] = None
        
        return results
    
    def get_qr_codes_list(self) -> list:
        """Get list of all generated QR codes"""
        qr_dir = os.path.join(self.config.STATIC_DIR, 'qr_codes')
        
        if not os.path.exists(qr_dir):
            return []
        
        qr_codes = []
        for filename in os.listdir(qr_dir):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                filepath = os.path.join(qr_dir, filename)
                file_stats = os.stat(filepath)
                
                qr_codes.append({
                    'filename': filename,
                    'filepath': filepath,
                    'size': file_stats.st_size,
                    'created': datetime.fromtimestamp(file_stats.st_ctime).isoformat(),
                    'type': self._get_qr_type(filename)
                })
        
        # Sort by creation time, newest first
        qr_codes.sort(key=lambda x: x['created'], reverse=True)
        return qr_codes
    
    def _get_qr_type(self, filename: str) -> str:
        """Determine QR code type from filename"""
        filename_lower = filename.lower()
        
        if 'branded' in filename_lower:
            return 'branded'
        elif 'styled' in filename_lower:
            return 'styled'
        elif 'basic' in filename_lower:
            return 'basic'
        else:
            return 'unknown'