import logging
import os
from typing import Dict, List, Optional, Any
import pandas as pd
from google.oauth2.credentials import Credentials
from google.oauth2.service_account import Credentials as ServiceAccountCredentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import json
from datetime import datetime

class GoogleSheetsService:
    def __init__(self, config):
        self.config = config
        self.sheet_id = config.GOOGLE_SHEET_ID
        self.credentials_file = config.GOOGLE_SHEETS_CREDENTIALS_JSON
        self.scopes = ['https://www.googleapis.com/auth/spreadsheets.readonly']
        
        self.logger = logging.getLogger(__name__)
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API"""
        try:
            # Check if credentials file exists
            if not os.path.exists(self.credentials_file):
                self.logger.error(f"Google credentials file not found: {self.credentials_file}")
                return
            
            # Load service account credentials
            credentials = ServiceAccountCredentials.from_service_account_file(
                self.credentials_file, 
                scopes=self.scopes
            )
            
            self.service = build('sheets', 'v4', credentials=credentials)
            self.logger.info("Successfully authenticated with Google Sheets API")
            
        except Exception as e:
            self.logger.error(f"Failed to authenticate with Google Sheets API: {e}")
            self.service = None
    
    def get_sheet_data(self, range_name: str = 'A:Z') -> Optional[List[List[Any]]]:
        """Get data from Google Sheet"""
        if not self.service:
            self.logger.error("Google Sheets service not authenticated")
            return None
        
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.sheet_id,
                range=range_name
            ).execute()
            
            values = result.get('values', [])
            self.logger.info(f"Retrieved {len(values)} rows from Google Sheet")
            return values
            
        except Exception as e:
            self.logger.error(f"Error retrieving data from Google Sheet: {e}")
            return None
    
    def get_form_responses(self) -> List[Dict[str, Any]]:
        """Get form responses from Google Sheet and convert to structured data"""
        raw_data = self.get_sheet_data()
        
        if not raw_data or len(raw_data) < 2:
            self.logger.warning("No data or insufficient data in Google Sheet")
            return []
        
        # First row contains headers
        headers = raw_data[0]
        responses = []
        
        for row_index, row in enumerate(raw_data[1:], start=2):
            # Pad row with empty strings if it's shorter than headers
            while len(row) < len(headers):
                row.append('')
            
            response = {}
            for col_index, header in enumerate(headers):
                if col_index < len(row):
                    response[self._clean_header(header)] = row[col_index]
                else:
                    response[self._clean_header(header)] = ''
            
            # Add metadata
            response['_row_number'] = row_index
            response['_raw_data'] = row
            responses.append(response)
        
        self.logger.info(f"Processed {len(responses)} form responses")
        return responses
    
    def _clean_header(self, header: str) -> str:
        """Clean and normalize header names"""
        # Common Google Forms field mappings
        header_mappings = {
            'Email Address': 'email',
            'Email': 'email',
            'Name': 'name',
            'Full Name': 'name',
            'First Name': 'first_name',
            'Last Name': 'last_name',
            'Phone Number': 'phone',
            'Phone': 'phone',
            'Mobile': 'phone',
            'Timestamp': 'timestamp',
            'Date': 'timestamp'
        }
        
        # Check for direct mapping
        if header in header_mappings:
            return header_mappings[header]
        
        # Clean the header: lowercase, replace spaces with underscores, remove special chars
        cleaned = header.lower().replace(' ', '_').replace('?', '').replace('!', '')
        cleaned = ''.join(c for c in cleaned if c.isalnum() or c == '_')
        
        return cleaned
    
    def get_new_responses_since(self, last_timestamp: str = None) -> List[Dict[str, Any]]:
        """Get new form responses since last check"""
        all_responses = self.get_form_responses()
        
        if not last_timestamp:
            return all_responses
        
        try:
            last_dt = datetime.fromisoformat(last_timestamp)
            new_responses = []
            
            for response in all_responses:
                # Try to parse timestamp from response
                timestamp_field = None
                for key in ['timestamp', 'date', 'submission_time']:
                    if key in response and response[key]:
                        timestamp_field = response[key]
                        break
                
                if timestamp_field:
                    try:
                        # Try to parse the timestamp
                        response_dt = pd.to_datetime(timestamp_field)
                        if response_dt > last_dt:
                            new_responses.append(response)
                    except:
                        # If parsing fails, include the response
                        new_responses.append(response)
                else:
                    # If no timestamp found, include the response
                    new_responses.append(response)
            
            self.logger.info(f"Found {len(new_responses)} new responses since {last_timestamp}")
            return new_responses
            
        except Exception as e:
            self.logger.error(f"Error filtering new responses: {e}")
            return all_responses
    
    def export_to_csv(self, filename: str = None) -> str:
        """Export sheet data to CSV"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"raffle_data_export_{timestamp}.csv"
        
        filepath = os.path.join(self.config.EXPORTS_DIR, filename)
        
        try:
            responses = self.get_form_responses()
            
            if not responses:
                self.logger.warning("No data to export")
                return filepath
            
            # Convert to DataFrame and export
            df = pd.DataFrame(responses)
            
            # Remove internal columns
            internal_cols = [col for col in df.columns if col.startswith('_')]
            df = df.drop(columns=internal_cols, errors='ignore')
            
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            df.to_csv(filepath, index=False)
            
            self.logger.info(f"Exported {len(responses)} responses to {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting to CSV: {e}")
            return None
    
    def export_to_excel(self, filename: str = None) -> str:
        """Export sheet data to Excel"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"raffle_data_export_{timestamp}.xlsx"
        
        filepath = os.path.join(self.config.EXPORTS_DIR, filename)
        
        try:
            responses = self.get_form_responses()
            
            if not responses:
                self.logger.warning("No data to export")
                return filepath
            
            # Convert to DataFrame and export
            df = pd.DataFrame(responses)
            
            # Remove internal columns
            internal_cols = [col for col in df.columns if col.startswith('_')]
            df = df.drop(columns=internal_cols, errors='ignore')
            
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            df.to_excel(filepath, index=False, engine='openpyxl')
            
            self.logger.info(f"Exported {len(responses)} responses to {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting to Excel: {e}")
            return None
    
    def get_response_count(self) -> int:
        """Get total number of responses"""
        responses = self.get_form_responses()
        return len(responses) if responses else 0
    
    def validate_required_fields(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Validate that required fields are present in response"""
        validation_result = {
            'valid': True,
            'missing_fields': [],
            'warnings': []
        }
        
        required_fields = ['email']  # At minimum, we need email
        
        for field in required_fields:
            if field not in response or not response[field].strip():
                validation_result['valid'] = False
                validation_result['missing_fields'].append(field)
        
        # Warn about recommended fields
        recommended_fields = ['name']
        for field in recommended_fields:
            if field not in response or not response[field].strip():
                validation_result['warnings'].append(f"Missing recommended field: {field}")
        
        return validation_result
    
    def test_connection(self) -> bool:
        """Test connection to Google Sheets"""
        try:
            if not self.service:
                return False
            
            # Try to get sheet metadata
            sheet_metadata = self.service.spreadsheets().get(
                spreadsheetId=self.sheet_id
            ).execute()
            
            sheet_title = sheet_metadata.get('properties', {}).get('title', 'Unknown')
            self.logger.info(f"Successfully connected to sheet: {sheet_title}")
            return True
            
        except Exception as e:
            self.logger.error(f"Connection test failed: {e}")
            return False