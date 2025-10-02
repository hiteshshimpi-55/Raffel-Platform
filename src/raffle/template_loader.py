"""
Email template loader utility
"""
import os
from typing import Dict, Any
from jinja2 import Environment, FileSystemLoader, select_autoescape

class EmailTemplateLoader:
    """Load and render email templates"""
    
    def __init__(self, templates_dir: str):
        self.templates_dir = templates_dir
        self.jinja_env = Environment(
            loader=FileSystemLoader(templates_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )
    
    def render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Render a template with the given context"""
        template = self.jinja_env.get_template(template_name)
        return template.render(**context)
    
    def get_html_template(self, template_name: str) -> str:
        """Get the path to an HTML template"""
        return os.path.join(self.templates_dir, 'html', f"{template_name}.html")
    
    def get_text_template(self, template_name: str) -> str:
        """Get the path to a text template"""
        return os.path.join(self.templates_dir, 'text', f"{template_name}.txt")
    
    def render_html_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Render an HTML template"""
        return self.render_template(f"html/{template_name}.html", context)
    
    def render_text_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Render a text template"""
        return self.render_template(f"text/{template_name}.txt", context)
