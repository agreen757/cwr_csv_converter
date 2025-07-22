"""
CWR Parser - Wrapper around the cwr-api library for parsing CWR files.

This module provides a simplified interface to the cwr-api library
for parsing Common Works Registration files.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

try:
    from cwr.parser.decoder.file import default_file_decoder
    from cwr.parser.encoder.cwrjson import JSONEncoder
except ImportError as e:
    raise ImportError(
        "CWR-API library is required. Install with: pip install cwr-api"
    ) from e

logger = logging.getLogger(__name__)


class CWRParseError(Exception):
    """Raised when CWR file parsing fails."""
    pass


class CWRParser:
    """
    A wrapper around the cwr-api library for parsing CWR files.
    
    This class provides a simplified interface to parse CWR files
    and extract structured data that can be converted to CSV format.
    """
    
    def __init__(self, validate: bool = True):
        """
        Initialize the CWR parser.
        
        Args:
            validate: Whether to perform validation during parsing
        """
        self.validate = validate
        self.encoder = JSONEncoder()
        logger.info(f"Initialized CWR parser with validation: {validate}")
    
    def parse_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Parse a CWR file and return structured data.
        
        Args:
            file_path: Path to the CWR file to parse
            
        Returns:
            Dictionary containing parsed CWR data
            
        Raises:
            CWRParseError: If the file cannot be parsed
            FileNotFoundError: If the file doesn't exist
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"CWR file not found: {file_path}")
        
        if not file_path.is_file():
            raise CWRParseError(f"Path is not a file: {file_path}")
        
        logger.info(f"Parsing CWR file: {file_path}")
        
        try:
            # Read file with latin-1 encoding as required by CWR standard
            with open(file_path, 'r', encoding='latin-1') as f:
                content = f.read()

            # Fix for CWR files that are missing the sender_type field
            if content.startswith('HDR') and not content.startswith('HDR  '):
                content = content[:3] + 'PB' + content[3:]
            
            # Prepare data dictionary as expected by cwr-api
            data = {
                'filename': file_path.name,
                'contents': content
            }
            
            # Parse the CWR content using the cwr-api library
            decoder = default_file_decoder()
            parsed_data = decoder.decode(data)
            
            # Convert to JSON-like structure for easier processing
            json_data = self.encoder.encode(parsed_data)
            
            logger.info(f"Successfully parsed CWR file: {file_path}")
            return json_data
            
        except Exception as e:
            error_msg = f"Failed to parse CWR file {file_path}: {str(e)}"
            logger.error(error_msg)
            raise CWRParseError(error_msg) from e
    
    def extract_works(self, parsed_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract work information from parsed CWR data.
        
        Args:
            parsed_data: Dictionary containing parsed CWR data
            
        Returns:
            List of dictionaries containing work information
        """
        works = []
        
        try:
            # Navigate through the CWR structure to find works
            if 'groups' in parsed_data:
                for group in parsed_data['groups']:
                    if 'transactions' in group:
                        for transaction in group['transactions']:
                            if transaction.get('transaction_type') in ['NWR', 'REV']:
                                work_data = self._extract_work_from_transaction(transaction)
                                if work_data:
                                    works.append(work_data)
            
            logger.info(f"Extracted {len(works)} works from CWR data")
            return works
            
        except Exception as e:
            logger.error(f"Error extracting works: {str(e)}")
            raise CWRParseError(f"Failed to extract works: {str(e)}") from e
    
    def _extract_work_from_transaction(self, transaction: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Extract work information from a single transaction.
        
        Args:
            transaction: Dictionary containing transaction data
            
        Returns:
            Dictionary containing work information or None if extraction fails
        """
        try:
            work_data = {
                'transaction_type': transaction.get('transaction_type'),
                'transaction_sequence': transaction.get('transaction_sequence_n'),
                'work_title': None,
                'work_id': None,
                'writers': [],
                'publishers': [],
                'alternate_titles': []
            }
            
            # Extract information from records in the transaction
            if 'records' in transaction:
                for record in transaction['records']:
                    record_type = record.get('record_type')
                    
                    if record_type in ['NWR', 'REV']:
                        # Work header record
                        work_data['work_title'] = record.get('work_title')
                        work_data['work_id'] = record.get('work_id')
                        work_data['submitter_work_n'] = record.get('submitter_work_n')
                        work_data['iswc'] = record.get('iswc')
                        work_data['copyright_date'] = record.get('copyright_date')
                        work_data['copyright_number'] = record.get('copyright_number')
                        work_data['musical_work_distribution_category'] = record.get('musical_work_distribution_category')
                        work_data['duration'] = record.get('duration')
                        work_data['recorded_indicator'] = record.get('recorded_indicator')
                        work_data['text_music_relationship'] = record.get('text_music_relationship')
                        work_data['language_code'] = record.get('language_code')
                        work_data['work_type'] = record.get('work_type')
                    
                    elif record_type == 'SWR':
                        # Writer record
                        writer_info = {
                            'writer_last_name': record.get('writer_last_name'),
                            'writer_first_name': record.get('writer_first_name'),
                            'writer_unknown_indicator': record.get('writer_unknown_indicator'),
                            'writer_designation_code': record.get('writer_designation_code'),
                            'work_for_hire': record.get('work_for_hire'),
                            'writer_ipi_name_n': record.get('writer_ipi_name_n'),
                            'writer_ipi_base_n': record.get('writer_ipi_base_n'),
                            'pr_society': record.get('pr_society'),
                            'pr_ownership_share': record.get('pr_ownership_share'),
                            'mr_society': record.get('mr_society'),
                            'mr_ownership_share': record.get('mr_ownership_share'),
                            'sr_society': record.get('sr_society'),
                            'sr_ownership_share': record.get('sr_ownership_share'),
                        }
                        work_data['writers'].append(writer_info)
                    
                    elif record_type == 'SPU':
                        # Publisher record
                        publisher_info = {
                            'publisher_name': record.get('publisher_name'),
                            'publisher_unknown_indicator': record.get('publisher_unknown_indicator'),
                            'publisher_ipi_name_n': record.get('publisher_ipi_name_n'),
                            'publisher_ipi_base_n': record.get('publisher_ipi_base_n'),
                            'submitter_agreement_n': record.get('submitter_agreement_n'),
                        }
                        work_data['publishers'].append(publisher_info)
                    
                    elif record_type == 'ALT':
                        # Alternate title record
                        alt_title = {
                            'alternate_title': record.get('alternate_title'),
                            'title_type': record.get('title_type'),
                            'language_code': record.get('language_code'),
                        }
                        work_data['alternate_titles'].append(alt_title)
            
            return work_data
            
        except Exception as e:
            logger.error(f"Error extracting work from transaction: {str(e)}")
            return None
    
    def get_file_info(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract file header information from parsed CWR data.
        
        Args:
            parsed_data: Dictionary containing parsed CWR data
            
        Returns:
            Dictionary containing file information
        """
        file_info = {}
        
        try:
            if 'header' in parsed_data:
                header = parsed_data['header']
                file_info = {
                    'sender_type': header.get('sender_type'),
                    'sender_id': header.get('sender_id'),
                    'sender_name': header.get('sender_name'),
                    'edi_standard': header.get('edi_standard'),
                    'creation_date': header.get('creation_date'),
                    'creation_time': header.get('creation_time'),
                    'transmission_date': header.get('transmission_date'),
                    'character_set': header.get('character_set'),
                }
            
            return file_info
            
        except Exception as e:
            logger.error(f"Error extracting file info: {str(e)}")
            return {}
