from pydantic import BaseModel, Field, types
from typing import List, Optional, Any
from datetime import datetime

class EntitySchema(BaseModel):
    ips: List[str] = Field(default_factory=list)
    ports: List[str] = Field(default_factory=list)
    error_codes: List[str] = Field(default_factory=list)

class TicketSchema(BaseModel):
    ticket_id: str
    raw_text: str
    timestamp_processed: Optional[str]
    ips: List[str] = Field(default_factory=list)
    ports: List[str] = Field(default_factory=list)
    error_codes: List[str] = Field(default_factory=list)
    anomaly_score: float = 0.0
    is_anomaly: bool = False
    
class ValidationReport(BaseModel):
    total_records: int
    valid_records: int
    invalid_records: int
    errors: List[str]

class DataValidator:
    def validate_batch(self, tickets: List[dict]) -> tuple[List[dict], ValidationReport]:
        valid_tickets = []
        errors = []
        for ticket in tickets:
            try:
                # Validate using Pydantic model
                validated_ticket = TicketSchema(**ticket)
                valid_tickets.append(validated_ticket.model_dump())
            except Exception as e:
                errors.append(f"Ticket ID {ticket.get('ticket_id', 'Unknown')}: {str(e)}")
        
        report = ValidationReport(
            total_records=len(tickets),
            valid_records=len(valid_tickets),
            invalid_records=len(errors),
            errors=errors
        )
        return valid_tickets, report
