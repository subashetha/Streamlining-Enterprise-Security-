import logging
from typing import List
import pandas as pd
from .parser import TicketParser
from .entity_extractor import EntityExtractor
from .anomaly_detector import AnomalyDetector
from .feature_engineer import FeatureEngineer
from .validators import DataValidator
from .config import config

# Setup logging
logging.basicConfig(level=config.LOG_LEVEL, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("ETLPipeline")

class ETLPipeline:
    def __init__(self):
        self.parser = TicketParser()
        self.extractor = EntityExtractor()
        self.detector = AnomalyDetector()
        self.feature_engineer = FeatureEngineer()
        self.validator = DataValidator()

    def run(self, raw_data: List[str]):
        logger.info("Starting ETL Pipeline run...")
        
        # 1. Parse
        logger.info(f"Parsing {len(raw_data)} raw tickets...")
        parsed_data = self.parser.parse(raw_data)
        
        # 2. Extract Entities
        logger.info("Extracting entities...")
        extracted_data = self.extractor.process_batch(parsed_data)
        
        # 3. Detect Anomalies
        logger.info("Detecting anomalies...")
        analyzed_data = self.detector.detect_anomalies(extracted_data)
        
        # 4. Feature Engineering
        logger.info("Generating features...")
        feature_df = self.feature_engineer.generate_features(analyzed_data)
        
        # 5. Validation (Post-processing check or Pre-feature check depending on logic)
        # Here we validate the list of dicts before final output or after analysis
        logger.info("Validating data...")
        valid_data, report = self.validator.validate_batch(analyzed_data)
        
        logger.info(f"Validation Report: {report.valid_records} valid, {report.invalid_records} invalid.")
        
        # Convert back to DF for output if needed, or keep as valid_data list
        result_df = pd.DataFrame(valid_data)
        
        # Merge features back if needed, but feature_df was created from analyzed_data
        # which might be slightly different if validation dropped rows.
        # For simplicity, we stick to the flow where validation just flags or logs for now, or we re-generate features on valid data.
        
        logger.info("Pipeline run completed.")
        return result_df, report

if __name__ == "__main__":
    # Simple test run
    sample_data = [
        "Connection refused from 192.168.1.1 on port 8080",
        "Critical error 500 at 2023-10-27T10:00:00"
    ]
    pipeline = ETLPipeline()
    df, val_report = pipeline.run(sample_data)
    print(df.head())
