import logging
from typing import Dict, Any
from datetime import datetime, timezone

class RaffleService:
    def __init__(self, config, raffle_manager, email_service, sheets_service):
        self.config = config
        self.raffle_manager = raffle_manager
        self.email_service = email_service
        self.sheets_service = sheets_service
        self.logger = logging.getLogger(__name__)
    
    def start_raffle(self) -> Dict[str, Any]:
        """Start a raffle with pre-notification"""
        try:
            self.logger.info("Raffle started - sending pre-notifications")
            
            eligible_participants = self.raffle_manager.get_eligible_participants()
            
            if not eligible_participants:
                return {
                    'success': False,
                    'message': 'No eligible participants for raffle',
                    'eligible_count': 0
                }
            
            # Send pre-winner notification to all eligible participants
            self._send_pre_winner_notification()
            
            return {
                'success': True,
                'message': f'Raffle started! {len(eligible_participants)} participants notified. Winner will be selected in {self.config.NOTIFICATION_MINUTES_BEFORE} minutes.',
                'eligible_count': len(eligible_participants)
            }
                
        except Exception as e:
            self.logger.error(f"Error starting raffle: {e}")
            return {
                'success': False,
                'message': f'Error: {str(e)}',
                'eligible_count': 0
            }
    
    def select_winner(self) -> Dict[str, Any]:
        """Manually select a winner"""
        try:
            self.logger.info("Manual winner selection triggered")
            
            eligible_participants = self.raffle_manager.get_eligible_participants()
            
            if not eligible_participants:
                return {
                    'success': False,
                    'message': 'No eligible participants',
                    'winner': None
                }
            
            winner = self.raffle_manager.select_winner()
            
            if winner:
                self.email_service.send_winner_announcement(winner)
                return {
                    'success': True,
                    'message': f'Winner selected: {winner["name"]}',
                    'winner': winner
                }
            else:
                return {
                    'success': False,
                    'message': 'Winner selection failed',
                    'winner': None
                }
                
        except Exception as e:
            self.logger.error(f"Error in manual winner selection: {e}")
            return {
                'success': False,
                'message': f'Error: {str(e)}',
                'winner': None
            }
    
    def sync_participants(self) -> Dict[str, Any]:
        """Manually sync participants from Google Sheets"""
        try:
            self.logger.info("Manual data sync triggered")
            
            before_count = len(self.raffle_manager.get_all_participants())
            self._sync_participants()
            after_count = len(self.raffle_manager.get_all_participants())
            
            added_count = after_count - before_count
            
            return {
                'success': True,
                'message': f'Sync completed. Added {added_count} new participants.',
                'added_count': added_count,
                'total_participants': after_count
            }
            
        except Exception as e:
            self.logger.error(f"Error in manual sync: {e}")
            return {
                'success': False,
                'message': f'Sync failed: {str(e)}',
                'added_count': 0
            }
    
    def _send_pre_winner_notification(self):
        """Send notification before winner selection"""
        try:
            eligible_participants = self.raffle_manager.get_eligible_participants()
            
            if not eligible_participants:
                self.logger.info("No eligible participants for pre-winner notification")
                return
            
            # Send notification to all eligible participants
            # Hi [First Name],
            # It’s almost time! In 10 minutes, we’ll be selecting the winner of the Flexprice Raffle at Vapicon.
            # 📍 Come to the booth to witness the selection live.
            # 👥 There are currently [X] eligible participants.

            # Best of luck! 🍀
            # — Team Flexprice

            subject = "⏳ Winner Selection Starts in 10 Minutes!"
            content = f"""
            <html>
            <body>
                <p>Get ready! We're selecting a winner in just {self.config.NOTIFICATION_MINUTES_BEFORE} minutes!</p>
                <p>Please come to the booth to witness the winner selection!</p>
                <p>There are currently {len(eligible_participants)} eligible participants.</p>
                <p>Good luck to everyone! 🍀</p>
            </body>
            </html>
            """
            
            # Send notifications to all participants
            self.email_service.send_bulk_notifications(eligible_participants, subject, content)
            
            self.logger.info(f"Pre-winner notification sent to {len(eligible_participants)} participants")
            
        except Exception as e:
            self.logger.error(f"Error sending pre-winner notification: {e}")
    
    def _sync_participants(self):
        """Sync new participants from Google Sheets"""
        try:            
            # Get new responses since last sync
            new_responses = self.sheets_service.get_form_responses()
            
            added_count = 0
            for response in new_responses:
                # Validate response
                validation = self.sheets_service.validate_required_fields(response)
                
                if not validation['valid']:
                    self.logger.warning(f"Invalid response (missing {validation['missing_fields']}): {response}")
                    continue
                
                self.logger.info(f"Valid response: {response}")
                # Check if participant already exists
                existing_participant = self.raffle_manager.get_participant_by_email(response['email'])
                if existing_participant:
                    self.logger.debug(f"Participant already exists: {response['email']}")
                    continue
                
                # Add participant to raffle
                ticket_id = self.raffle_manager.add_participant(response)
                
                # Get the full participant data for email
                participant = self.raffle_manager.get_participant_by_ticket(ticket_id)
                
                # Send confirmation email
                self.email_service.send_ticket_confirmation(participant)
                
                added_count += 1
            
            
            if added_count > 0:
                self.logger.info(f"Added {added_count} new participants from Google Sheets")
            
        except Exception as e:
            self.logger.error(f"Error syncing participants: {e}")
