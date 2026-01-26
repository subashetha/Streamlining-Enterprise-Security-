import spacy
import re
from typing import Dict, List, Any
from .config import config

class EntityExtractor:
    def __init__(self):
        try:
            self.nlp = spacy.load(config.SPACY_MODEL)
        except OSError:
            print(f"Warning: spaCy model '{config.SPACY_MODEL}' not found. Downloading...")
            from spacy.cli import download
            download(config.SPACY_MODEL)
            self.nlp = spacy.load(config.SPACY_MODEL)

        # Regex patterns
        self.ip_pattern = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
        self.port_pattern = re.compile(r'\b(?:port|Port)\s*:?\s*(\d{2,5})\b')
        self.error_code_pattern = re.compile(r'\b(?:Error|ERR|Code)\s*:?\s*(\d{3,})\b', re.IGNORECASE)

    def extract_entities(self, text: str) -> Dict[str, Any]:
        doc = self.nlp(text)
        
        entities = {
            "ips": self.ip_pattern.findall(text),
            "ports": self.port_pattern.findall(text),
            "error_codes": self.error_code_pattern.findall(text),
            "timestamps": [], # Placeholder for specific timestamp regex if needed beyond spacy
            "named_entities": [(ent.text, ent.label_) for ent in doc.ents]
        }
        
        return entities

    def process_batch(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        for ticket in tickets:
            extracted = self.extract_entities(ticket.get("raw_text", ""))
            ticket.update(extracted)
        return tickets
