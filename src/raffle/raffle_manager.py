import uuid
import random
import logging
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
import json
import os

class RaffleManager:
    def __init__(self, config):
        self.config = config
        self.participants = {}
        self.winners = set()
        self.raffle_data_file = os.path.join(config.BASE_DIR, 'data', 'raffle_data.json')
        
        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(os.path.join(config.LOGS_DIR, 'raffle.log')),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Load existing data
        self._load_raffle_data()
        
    def _load_raffle_data(self):
        """Load raffle data from persistent storage"""
        try:
            if os.path.exists(self.raffle_data_file):
                with open(self.raffle_data_file, 'r') as f:
                    data = json.load(f)
                    self.participants = data.get('participants', {})
                    self.winners = set(data.get('winners', []))
                    self.last_sync_timestamp = data.get('last_sync_timestamp')
                    self.logger.info(f"Loaded {len(self.participants)} participants and {len(self.winners)} winners")
        except Exception as e:
            self.logger.error(f"Error loading raffle data: {e}")
            self.participants = {}
            self.winners = set()
            self.last_sync_timestamp = None
    
    def _save_raffle_data(self):
        """Save raffle data to persistent storage"""
        try:
            os.makedirs(os.path.dirname(self.raffle_data_file), exist_ok=True)
            data = {
                'participants': self.participants,
                'winners': list(self.winners),
                'last_updated': datetime.now(timezone.utc).isoformat(),
                'last_sync_timestamp': self.last_sync_timestamp
            }
            with open(self.raffle_data_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving raffle data: {e}")
    
    def generate_ticket_id(self) -> str:
        """Generate a unique 6-digit ticket ID"""
        # Generate a 6-digit number, ensuring it's unique
        while True:
            ticket_number = random.randint(100000, 999999)
            if str(ticket_number) not in self.participants:
                return str(ticket_number)
    
    def add_participant(self, participant_data: Dict[str, Any]) -> str:
        """Add a new participant to the raffle"""
        ticket_id = self.generate_ticket_id()
        
        participant_info = {
            'ticket_id': ticket_id,
            'email': participant_data.get('email'),
            'name': participant_data.get('name', 'Anonymous'),
            'phone': participant_data.get('phone'),
            'entry_time': datetime.now(timezone.utc).isoformat(),
            'form_data': participant_data,
            'is_winner': False
        }
        
        self.participants[ticket_id] = participant_info
        self._save_raffle_data()
        
        self.logger.info(f"Added participant: {participant_info['name']} ({participant_info['email']}) - Ticket: {ticket_id}")
        return ticket_id
    
    def get_eligible_participants(self) -> List[Dict[str, Any]]:
        """Get all participants who haven't won yet"""
        eligible = []
        for ticket_id, participant in self.participants.items():
            if ticket_id not in self.winners and not participant.get('is_winner', False):
                eligible.append(participant)
        return eligible
    
    def select_winner(self) -> Optional[Dict[str, Any]]:
        """Select a random winner from eligible participants"""
        eligible_participants = self.get_eligible_participants()
        
        if not eligible_participants:
            self.logger.warning("No eligible participants for winner selection")
            return None
        
        # Select random winner
        winner = random.choice(eligible_participants)
        ticket_id = winner['ticket_id']
        
        # Mark as winner
        self.winners.add(ticket_id)
        self.participants[ticket_id]['is_winner'] = True
        self.participants[ticket_id]['win_time'] = datetime.now(timezone.utc).isoformat()
        
        self._save_raffle_data()
        
        self.logger.info(f"Selected winner: {winner['name']} ({winner['email']}) - Ticket: {ticket_id}")
        return winner
    
    def get_participant_by_ticket(self, ticket_id: str) -> Optional[Dict[str, Any]]:
        """Get participant information by ticket ID"""
        return self.participants.get(ticket_id)
    
    def get_participant_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get participant information by email"""
        for participant in self.participants.values():
            if participant.get('email', '').lower() == email.lower():
                return participant
        return None
    
    def get_all_participants(self) -> List[Dict[str, Any]]:
        """Get all participants"""
        return list(self.participants.values())
    
    def get_all_winners(self) -> List[Dict[str, Any]]:
        """Get all winners"""
        winners = []
        for ticket_id in self.winners:
            if ticket_id in self.participants:
                winners.append(self.participants[ticket_id])
        return winners
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get raffle statistics"""
        eligible_count = len(self.get_eligible_participants())
        return {
            'total_participants': len(self.participants),
            'total_winners': len(self.winners),
            'eligible_participants': eligible_count,
            'completion_rate': len(self.winners) / len(self.participants) if self.participants else 0
        }
    
    def remove_participant(self, ticket_id: str) -> bool:
        """Remove a participant (admin function)"""
        if ticket_id in self.participants:
            del self.participants[ticket_id]
            self.winners.discard(ticket_id)
            self._save_raffle_data()
            self.logger.info(f"Removed participant with ticket: {ticket_id}")
            return True
        return False
    
    def reset_raffle(self) -> bool:
        """Reset the entire raffle (admin function)"""
        try:
            self.participants.clear()
            self.winners.clear()
            self._save_raffle_data()
            self.logger.warning("Raffle has been reset - all data cleared")
            return True
        except Exception as e:
            self.logger.error(f"Error resetting raffle: {e}")
            return False
    
    def get_last_sync_timestamp(self) -> Optional[str]:
        """Get the last sync timestamp"""
        return self.last_sync_timestamp
    
    def update_last_sync_timestamp(self):
        """Update the last sync timestamp to current time"""
        self.last_sync_timestamp = datetime.now(timezone.utc).isoformat()
        self._save_raffle_data()
        self.logger.debug(f"Updated last sync timestamp: {self.last_sync_timestamp}")