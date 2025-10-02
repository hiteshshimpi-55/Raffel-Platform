import pandas as pd
import os
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
import json
import csv

class DataExporter:
    def __init__(self, config, raffle_manager, sheets_service):
        self.config = config
        self.raffle_manager = raffle_manager
        self.sheets_service = sheets_service
        self.logger = logging.getLogger(__name__)
    
    def export_participants_csv(self, filename: str = None, include_winners_only: bool = False) -> str:
        """Export participant data to CSV"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            suffix = "winners" if include_winners_only else "all_participants"
            filename = f"raffle_export_{suffix}_{timestamp}.csv"
        
        filepath = os.path.join(self.config.EXPORTS_DIR, filename)
        
        try:
            # Get participant data
            if include_winners_only:
                participants = self.raffle_manager.get_all_winners()
            else:
                participants = self.raffle_manager.get_all_participants()
            
            if not participants:
                self.logger.warning(f"No participants to export ({'winners only' if include_winners_only else 'all'})")
                return filepath
            
            # Flatten the data for CSV export
            flattened_data = []
            for participant in participants:
                row = {
                    'ticket_id': participant.get('ticket_id', ''),
                    'email': participant.get('email', ''),
                    'name': participant.get('name', ''),
                    'phone': participant.get('phone', ''),
                    'entry_time': participant.get('entry_time', ''),
                    'is_winner': participant.get('is_winner', False),
                    'win_time': participant.get('win_time', ''),
                }
                
                # Add form data fields
                form_data = participant.get('form_data', {})
                for key, value in form_data.items():
                    if key not in row:  # Avoid overwriting existing fields
                        row[f'form_{key}'] = value
                
                flattened_data.append(row)
            
            # Convert to DataFrame and save
            df = pd.DataFrame(flattened_data)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            df.to_csv(filepath, index=False)
            
            self.logger.info(f"Exported {len(participants)} participants to CSV: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting participants to CSV: {e}")
            return None
    
    def export_participants_excel(self, filename: str = None, include_multiple_sheets: bool = True) -> str:
        """Export participant data to Excel with multiple sheets"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"raffle_export_complete_{timestamp}.xlsx"
        
        filepath = os.path.join(self.config.EXPORTS_DIR, filename)
        
        try:
            all_participants = self.raffle_manager.get_all_participants()
            all_winners = self.raffle_manager.get_all_winners()
            
            if not all_participants:
                self.logger.warning("No participants to export")
                return filepath
            
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                if include_multiple_sheets:
                    # All participants sheet
                    all_df = self._prepare_dataframe(all_participants)
                    all_df.to_excel(writer, sheet_name='All Participants', index=False)
                    
                    # Winners sheet
                    if all_winners:
                        winners_df = self._prepare_dataframe(all_winners)
                        winners_df.to_excel(writer, sheet_name='Winners', index=False)
                    
                    # Eligible participants sheet
                    eligible_participants = self.raffle_manager.get_eligible_participants()
                    if eligible_participants:
                        eligible_df = self._prepare_dataframe(eligible_participants)
                        eligible_df.to_excel(writer, sheet_name='Eligible Participants', index=False)
                    
                    # Summary sheet
                    summary_data = self._create_summary_data()
                    summary_df = pd.DataFrame([summary_data])
                    summary_df.to_excel(writer, sheet_name='Summary', index=False)
                    
                else:
                    # Single sheet with all participants
                    all_df = self._prepare_dataframe(all_participants)
                    all_df.to_excel(writer, sheet_name='Participants', index=False)
            
            self.logger.info(f"Exported complete data to Excel: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting to Excel: {e}")
            return None
    
    def export_form_responses_csv(self, filename: str = None) -> str:
        """Export raw Google Form responses to CSV"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"form_responses_export_{timestamp}.csv"
        
        try:
            filepath = self.sheets_service.export_to_csv(filename)
            if filepath:
                self.logger.info(f"Exported form responses to CSV: {filepath}")
            return filepath
        except Exception as e:
            self.logger.error(f"Error exporting form responses: {e}")
            return None
    
    def export_json(self, filename: str = None, include_raw_data: bool = False) -> str:
        """Export all data to JSON format"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"raffle_export_complete_{timestamp}.json"
        
        filepath = os.path.join(self.config.EXPORTS_DIR, filename)
        
        try:
            # Gather all data
            export_data = {
                'export_info': {
                    'timestamp': datetime.now().isoformat(),
                    'raffle_name': self.config.RAFFLE_NAME,
                    'total_participants': len(self.raffle_manager.get_all_participants()),
                    'total_winners': len(self.raffle_manager.get_all_winners()),
                    'eligible_participants': len(self.raffle_manager.get_eligible_participants())
                },
                'participants': self.raffle_manager.get_all_participants(),
                'winners': self.raffle_manager.get_all_winners(),
                'statistics': self.raffle_manager.get_statistics()
            }
            
            if include_raw_data:
                try:
                    form_responses = self.sheets_service.get_form_responses()
                    export_data['raw_form_responses'] = form_responses
                except Exception as e:
                    self.logger.warning(f"Could not include raw form responses: {e}")
            
            # Save to JSON
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Exported complete data to JSON: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting to JSON: {e}")
            return None
    
    def _prepare_dataframe(self, participants: List[Dict[str, Any]]) -> pd.DataFrame:
        """Prepare participant data for DataFrame export"""
        flattened_data = []
        
        for participant in participants:
            row = {
                'Ticket ID': participant.get('ticket_id', ''),
                'Email': participant.get('email', ''),
                'Name': participant.get('name', ''),
                'Phone': participant.get('phone', ''),
                'Entry Time': participant.get('entry_time', ''),
                'Is Winner': 'Yes' if participant.get('is_winner', False) else 'No',
                'Win Time': participant.get('win_time', ''),
            }
            
            # Add form data fields with proper formatting
            form_data = participant.get('form_data', {})
            for key, value in form_data.items():
                if key not in ['ticket_id', 'email', 'name', 'phone', 'entry_time']:
                    # Clean up field names for better readability
                    clean_key = key.replace('_', ' ').title()
                    row[clean_key] = value
            
            flattened_data.append(row)
        
        return pd.DataFrame(flattened_data)
    
    def _create_summary_data(self) -> Dict[str, Any]:
        """Create summary statistics"""
        stats = self.raffle_manager.get_statistics()
        
        return {
            'Raffle Name': self.config.RAFFLE_NAME,
            'Export Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'Total Participants': stats['total_participants'],
            'Total Winners': stats['total_winners'],
            'Eligible Participants': stats['eligible_participants'],
            'Completion Rate': f"{stats['completion_rate']:.2%}",
            'Winner Selection Interval': f"{self.config.WINNER_SELECTION_INTERVAL} seconds",
            'Form URL': self.config.GOOGLE_FORM_URL
        }
    
    def export_all_formats(self) -> Dict[str, str]:
        """Export data in all available formats"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        results = {}
        
        # CSV exports
        try:
            csv_all = self.export_participants_csv(f"all_participants_{timestamp}.csv", False)
            results['csv_all_participants'] = csv_all
        except Exception as e:
            self.logger.error(f"Failed to export all participants CSV: {e}")
            results['csv_all_participants'] = None
        
        try:
            csv_winners = self.export_participants_csv(f"winners_{timestamp}.csv", True)
            results['csv_winners'] = csv_winners
        except Exception as e:
            self.logger.error(f"Failed to export winners CSV: {e}")
            results['csv_winners'] = None
        
        # Excel export
        try:
            excel_complete = self.export_participants_excel(f"complete_export_{timestamp}.xlsx", True)
            results['excel_complete'] = excel_complete
        except Exception as e:
            self.logger.error(f"Failed to export Excel: {e}")
            results['excel_complete'] = None
        
        # JSON export
        try:
            json_complete = self.export_json(f"complete_export_{timestamp}.json", True)
            results['json_complete'] = json_complete
        except Exception as e:
            self.logger.error(f"Failed to export JSON: {e}")
            results['json_complete'] = None
        
        # Form responses CSV
        try:
            form_csv = self.export_form_responses_csv(f"form_responses_{timestamp}.csv")
            results['form_responses_csv'] = form_csv
        except Exception as e:
            self.logger.error(f"Failed to export form responses: {e}")
            results['form_responses_csv'] = None
        
        return results
    
    def get_export_files_list(self) -> List[Dict[str, Any]]:
        """Get list of all export files"""
        if not os.path.exists(self.config.EXPORTS_DIR):
            return []
        
        export_files = []
        for filename in os.listdir(self.config.EXPORTS_DIR):
            if filename.lower().endswith(('.csv', '.xlsx', '.json')):
                filepath = os.path.join(self.config.EXPORTS_DIR, filename)
                file_stats = os.stat(filepath)
                
                export_files.append({
                    'filename': filename,
                    'filepath': filepath,
                    'size': self._format_file_size(file_stats.st_size),
                    'size_bytes': file_stats.st_size,
                    'created': datetime.fromtimestamp(file_stats.st_ctime).isoformat(),
                    'modified': datetime.fromtimestamp(file_stats.st_mtime).isoformat(),
                    'type': self._get_file_type(filename)
                })
        
        # Sort by modification time, newest first
        export_files.sort(key=lambda x: x['modified'], reverse=True)
        return export_files
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
    
    def _get_file_type(self, filename: str) -> str:
        """Get file type from extension"""
        extension = filename.lower().split('.')[-1]
        return extension if extension in ['csv', 'xlsx', 'json'] else 'unknown'