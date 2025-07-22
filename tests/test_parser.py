"""Tests for the CWR parser module."""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, mock_open

from cwr_csv_converter.parser import CWRParser, CWRParseError


class TestCWRParser:
    """Test cases for the CWRParser class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.parser = CWRParser()
    
    def test_parser_initialization_default(self):
        """Test parser initialization with default parameters."""
        parser = CWRParser()
        assert parser.validate is True
        assert parser.encoder is not None
    
    def test_parser_initialization_no_validation(self):
        """Test parser initialization with validation disabled."""
        parser = CWRParser(validate=False)
        assert parser.validate is False
    
    @patch('cwr_csv_converter.parser.default_file_decoder')
    @patch('builtins.open', new_callable=mock_open, read_data="test cwr content")
    def test_parse_file_success(self, mock_file, mock_decoder):
        """Test successful CWR file parsing."""
        # Mock the decoder response
        mock_parsed_data = {'header': {'sender_name': 'Test Sender'}}
        mock_decoder.decode.return_value = mock_parsed_data
        
        # Mock the encoder
        mock_json_data = {'parsed': 'data'}
        self.parser.encoder.encode = Mock(return_value=mock_json_data)
        
        # Test file path
        test_file = Path("test.cwr")
        
        with patch.object(test_file, 'exists', return_value=True), \
             patch.object(test_file, 'is_file', return_value=True):
            
            result = self.parser.parse_file(test_file)
            
            # Verify calls
            mock_file.assert_called_once_with(test_file, 'r', encoding='utf-8')
            mock_decoder.decode.assert_called_once_with("test cwr content")
            self.parser.encoder.encode.assert_called_once_with(mock_parsed_data)
            
            # Verify result
            assert result == mock_json_data
    
    def test_parse_file_not_exists(self):
        """Test parsing with non-existent file."""
        test_file = Path("nonexistent.cwr")
        
        with pytest.raises(FileNotFoundError, match="CWR file not found"):
            self.parser.parse_file(test_file)
    
    def test_parse_file_not_file(self):
        """Test parsing with directory instead of file."""
        test_file = Path("test_directory")
        
        with patch.object(test_file, 'exists', return_value=True), \
             patch.object(test_file, 'is_file', return_value=False):
            
            with pytest.raises(CWRParseError, match="Path is not a file"):
                self.parser.parse_file(test_file)
    
    @patch('cwr_csv_converter.parser.default_file_decoder')
    @patch('builtins.open', new_callable=mock_open, read_data="invalid content")
    def test_parse_file_decoder_error(self, mock_file, mock_decoder):
        """Test parsing with decoder error."""
        # Mock decoder to raise an exception
        mock_decoder.decode.side_effect = ValueError("Invalid CWR format")
        
        test_file = Path("test.cwr")
        
        with patch.object(test_file, 'exists', return_value=True), \
             patch.object(test_file, 'is_file', return_value=True):
            
            with pytest.raises(CWRParseError, match="Failed to parse CWR file"):
                self.parser.parse_file(test_file)
    
    def test_extract_works_empty_data(self):
        """Test extracting works from empty parsed data."""
        parsed_data = {}
        result = self.parser.extract_works(parsed_data)
        assert result == []
    
    def test_extract_works_no_groups(self):
        """Test extracting works when no groups present."""
        parsed_data = {'header': 'test'}
        result = self.parser.extract_works(parsed_data)
        assert result == []
    
    def test_extract_works_success(self):
        """Test successful work extraction."""
        parsed_data = {
            'groups': [
                {
                    'transactions': [
                        {
                            'transaction_type': 'NWR',
                            'transaction_sequence_n': '00000001',
                            'records': [
                                {
                                    'record_type': 'NWR',
                                    'work_title': 'Test Work',
                                    'work_id': 'W123456789',
                                    'iswc': 'T1234567890',
                                    'duration': '000300'
                                },
                                {
                                    'record_type': 'SWR',
                                    'writer_first_name': 'John',
                                    'writer_last_name': 'Doe',
                                    'writer_ipi_name_n': '123456789',
                                    'pr_ownership_share': '100.00'
                                },
                                {
                                    'record_type': 'SPU',
                                    'publisher_name': 'Test Publisher',
                                    'publisher_ipi_name_n': '987654321'
                                },
                                {
                                    'record_type': 'ALT',
                                    'alternate_title': 'Alternative Title',
                                    'title_type': 'AT',
                                    'language_code': 'EN'
                                }
                            ]
                        }
                    ]
                }
            ]
        }
        
        result = self.parser.extract_works(parsed_data)
        
        assert len(result) == 1
        work = result[0]
        
        # Check work data
        assert work['transaction_type'] == 'NWR'
        assert work['work_title'] == 'Test Work'
        assert work['work_id'] == 'W123456789'
        assert work['iswc'] == 'T1234567890'
        assert work['duration'] == '000300'
        
        # Check writers
        assert len(work['writers']) == 1
        writer = work['writers'][0]
        assert writer['writer_first_name'] == 'John'
        assert writer['writer_last_name'] == 'Doe'
        assert writer['writer_ipi_name_n'] == '123456789'
        assert writer['pr_ownership_share'] == '100.00'
        
        # Check publishers
        assert len(work['publishers']) == 1
        publisher = work['publishers'][0]
        assert publisher['publisher_name'] == 'Test Publisher'
        assert publisher['publisher_ipi_name_n'] == '987654321'
        
        # Check alternate titles
        assert len(work['alternate_titles']) == 1
        alt_title = work['alternate_titles'][0]
        assert alt_title['alternate_title'] == 'Alternative Title'
        assert alt_title['title_type'] == 'AT'
        assert alt_title['language_code'] == 'EN'
    
    def test_extract_works_revision_transaction(self):
        """Test extracting works with revision transaction type."""
        parsed_data = {
            'groups': [
                {
                    'transactions': [
                        {
                            'transaction_type': 'REV',
                            'transaction_sequence_n': '00000001',
                            'records': [
                                {
                                    'record_type': 'REV',
                                    'work_title': 'Revised Work',
                                    'work_id': 'W987654321'
                                }
                            ]
                        }
                    ]
                }
            ]
        }
        
        result = self.parser.extract_works(parsed_data)
        
        assert len(result) == 1
        work = result[0]
        assert work['transaction_type'] == 'REV'
        assert work['work_title'] == 'Revised Work'
    
    def test_extract_works_invalid_transaction(self):
        """Test extracting works with invalid transaction type."""
        parsed_data = {
            'groups': [
                {
                    'transactions': [
                        {
                            'transaction_type': 'INVALID',
                            'records': []
                        }
                    ]
                }
            ]
        }
        
        result = self.parser.extract_works(parsed_data)
        assert result == []
    
    def test_get_file_info_success(self):
        """Test successful file info extraction."""
        parsed_data = {
            'header': {
                'sender_type': 'PUB',
                'sender_id': 'TEST001',
                'sender_name': 'Test Publisher',
                'edi_standard': 'CWR',
                'creation_date': '20240101',
                'creation_time': '1200',
                'transmission_date': '20240101',
                'character_set': 'ASCII'
            }
        }
        
        result = self.parser.get_file_info(parsed_data)
        
        assert result['sender_type'] == 'PUB'
        assert result['sender_id'] == 'TEST001'
        assert result['sender_name'] == 'Test Publisher'
        assert result['edi_standard'] == 'CWR'
        assert result['creation_date'] == '20240101'
        assert result['creation_time'] == '1200'
        assert result['transmission_date'] == '20240101'
        assert result['character_set'] == 'ASCII'
    
    def test_get_file_info_empty_data(self):
        """Test file info extraction with empty data."""
        parsed_data = {}
        result = self.parser.get_file_info(parsed_data)
        assert result == {}
    
    def test_get_file_info_no_header(self):
        """Test file info extraction with no header."""
        parsed_data = {'groups': []}
        result = self.parser.get_file_info(parsed_data)
        assert result == {}
    
    def test_extract_work_from_transaction_none_on_error(self):
        """Test that _extract_work_from_transaction returns None on error."""
        # Create malformed transaction data that would cause an exception
        malformed_transaction = {
            'records': [
                {
                    'record_type': None,  # This should cause issues
                    'invalid_field': 'test'
                }
            ]
        }
        
        # The method should handle the error and return None
        result = self.parser._extract_work_from_transaction(malformed_transaction)
        assert result is None