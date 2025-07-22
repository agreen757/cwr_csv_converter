"""
CWR to CSV Converter - Convert parsed CWR data to CSV format.

This module handles the conversion of parsed CWR data structures
into various CSV formats for analysis and reporting.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import pandas as pd

from .new_parser import NewCWRParser, CWRParseError

logger = logging.getLogger(__name__)


class CWRConversionError(Exception):
    """Raised when CWR to CSV conversion fails."""
    pass


class CWRConverter:
    """
    Convert CWR files to CSV format.
    
    This class handles the conversion of Common Works Registration files
    to various CSV formats including flat, structured, and summary formats.
    """
    
    def __init__(self, parser: Optional[NewCWRParser] = None):
        """
        Initialize the CWR converter.
        
        Args:
            parser: Optional CWRParser instance. If None, creates a new one.
        """
        self.parser = parser or NewCWRParser()
        logger.info("Initialized CWR converter")
    
    def convert_file(
        self, 
        input_file: Union[str, Path], 
        output_dir: Optional[Union[str, Path]] = None,
        output_format: str = "flat",
        include_metadata: bool = True
    ) -> List[Path]:
        """
        Convert a CWR file to CSV format.
        
        Args:
            input_file: Path to the input CWR file
            output_dir: Output directory for CSV files (default: current directory)
            output_format: Output format ("flat", "structured", "summary")
            include_metadata: Whether to include metadata in the output
            
        Returns:
            List of paths to generated CSV files
            
        Raises:
            CWRConversionError: If conversion fails
        """
        input_path = Path(input_file)
        output_path = Path(output_dir) if output_dir else Path.cwd()
        
        if not output_path.exists():
            output_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Converting {input_path} to CSV format: {output_format}")
        
        try:
            # Parse the CWR file
            parsed_data = self.parser.parse_file(input_path)
            
            # Generate CSV files based on format
            if output_format == "flat":
                return self._create_flat_csv(parsed_data, input_path, output_path, include_metadata)
            elif output_format == "structured":
                return self._create_structured_csv(parsed_data, input_path, output_path, include_metadata)
            elif output_format == "summary":
                return self._create_summary_csv(parsed_data, input_path, output_path, include_metadata)
            else:
                raise CWRConversionError(f"Unsupported output format: {output_format}")
        
        except CWRParseError as e:
            raise CWRConversionError(f"Failed to parse CWR file: {str(e)}") from e
        except Exception as e:
            error_msg = f"Failed to convert CWR file to CSV: {str(e)}"
            logger.error(error_msg)
            raise CWRConversionError(error_msg) from e
    
    def _create_flat_csv(
        self, 
        parsed_data: Dict[str, Any], 
        input_path: Path, 
        output_path: Path,
        include_metadata: bool
    ) -> List[Path]:
        """
        Create a single flat CSV file with all work data.
        
        Args:
            parsed_data: Parsed CWR data
            input_path: Path to input CWR file
            output_path: Output directory
            include_metadata: Whether to include metadata
            
        Returns:
            List containing path to the generated CSV file
        """
        works = self.parser.extract_works(parsed_data)
        flat_data = []
        
        for work in works:
            # Create base work record
            base_record = {
                'transaction_type': work.get('transaction_type'),
                'transaction_sequence': work.get('transaction_sequence'),
                'work_title': work.get('work_title'),
                'work_id': work.get('work_id'),
                'submitter_work_n': work.get('submitter_work_n'),
                'iswc': work.get('iswc'),
                'copyright_date': work.get('copyright_date'),
                'copyright_number': work.get('copyright_number'),
                'musical_work_distribution_category': work.get('musical_work_distribution_category'),
                'duration': work.get('duration'),
                'recorded_indicator': work.get('recorded_indicator'),
                'text_music_relationship': work.get('text_music_relationship'),
                'language_code': work.get('language_code'),
                'work_type': work.get('work_type'),
            }
            
            # Add metadata if requested
            if include_metadata:
                file_info = self.parser.get_file_info(parsed_data)
                base_record.update({
                    'file_sender_id': file_info.get('sender_id'),
                    'file_sender_name': file_info.get('sender_name'),
                    'file_creation_date': file_info.get('creation_date'),
                    'file_transmission_date': file_info.get('transmission_date'),
                })
            
            # Flatten writers, publishers, and alternate titles
            writers = work.get('writers', [])
            publishers = work.get('publishers', [])
            alt_titles = work.get('alternate_titles', [])
            
            if not writers and not publishers:
                # Add work without writer/publisher details
                flat_data.append(base_record.copy())
            else:
                # Create combinations of writers and publishers
                max_items = max(len(writers), len(publishers), 1)
                
                for i in range(max_items):
                    record = base_record.copy()
                    
                    # Add writer information
                    if i < len(writers):
                        writer = writers[i]
                        record.update({
                            'writer_last_name': writer.get('writer_last_name'),
                            'writer_first_name': writer.get('writer_first_name'),
                            'writer_unknown_indicator': writer.get('writer_unknown_indicator'),
                            'writer_designation_code': writer.get('writer_designation_code'),
                            'work_for_hire': writer.get('work_for_hire'),
                            'writer_ipi_name_n': writer.get('writer_ipi_name_n'),
                            'writer_ipi_base_n': writer.get('writer_ipi_base_n'),
                            'writer_pr_society': writer.get('pr_society'),
                            'writer_pr_ownership_share': writer.get('pr_ownership_share'),
                            'writer_mr_society': writer.get('mr_society'),
                            'writer_mr_ownership_share': writer.get('mr_ownership_share'),
                            'writer_sr_society': writer.get('sr_society'),
                            'writer_sr_ownership_share': writer.get('sr_ownership_share'),
                        })
                    
                    # Add publisher information
                    if i < len(publishers):
                        publisher = publishers[i]
                        record.update({
                            'publisher_name': publisher.get('publisher_name'),
                            'publisher_unknown_indicator': publisher.get('publisher_unknown_indicator'),
                            'publisher_ipi_name_n': publisher.get('publisher_ipi_name_n'),
                            'publisher_ipi_base_n': publisher.get('publisher_ipi_base_n'),
                            'submitter_agreement_n': publisher.get('submitter_agreement_n'),
                        })
                    
                    # Add alternate titles (concatenated)
                    if alt_titles:
                        alt_title_list = [alt.get('alternate_title') for alt in alt_titles if alt.get('alternate_title')]
                        record['alternate_titles'] = '; '.join(alt_title_list) if alt_title_list else None
                    
                    flat_data.append(record)
        
        # Create DataFrame and save to CSV
        if flat_data:
            df = pd.DataFrame(flat_data)
        else:
            # Create empty DataFrame with expected columns
            df = pd.DataFrame(columns=['work_title', 'transaction_type'])
        
        output_file = output_path / f"{input_path.stem}_flat.csv"
        df.to_csv(output_file, index=False)
        
        logger.info(f"Created flat CSV: {output_file} ({len(df)} rows)")
        return [output_file]
    
    def _create_structured_csv(
        self, 
        parsed_data: Dict[str, Any], 
        input_path: Path, 
        output_path: Path,
        include_metadata: bool
    ) -> List[Path]:
        """
        Create separate CSV files for different record types.
        
        Args:
            parsed_data: Parsed CWR data
            input_path: Path to input CWR file
            output_path: Output directory
            include_metadata: Whether to include metadata
            
        Returns:
            List of paths to generated CSV files
        """
        works = self.parser.extract_works(parsed_data)
        output_files = []
        
        # Prepare data structures
        works_data = []
        writers_data = []
        publishers_data = []
        alt_titles_data = []
        
        for work_idx, work in enumerate(works):
            work_id = work.get('work_id') or f"work_{work_idx}"
            
            # Works data
            work_record = {
                'work_id': work_id,
                'transaction_type': work.get('transaction_type'),
                'transaction_sequence': work.get('transaction_sequence'),
                'work_title': work.get('work_title'),
                'submitter_work_n': work.get('submitter_work_n'),
                'iswc': work.get('iswc'),
                'copyright_date': work.get('copyright_date'),
                'copyright_number': work.get('copyright_number'),
                'musical_work_distribution_category': work.get('musical_work_distribution_category'),
                'duration': work.get('duration'),
                'recorded_indicator': work.get('recorded_indicator'),
                'text_music_relationship': work.get('text_music_relationship'),
                'language_code': work.get('language_code'),
                'work_type': work.get('work_type'),
            }
            
            if include_metadata:
                file_info = self.parser.get_file_info(parsed_data)
                work_record.update({
                    'file_sender_id': file_info.get('sender_id'),
                    'file_sender_name': file_info.get('sender_name'),
                    'file_creation_date': file_info.get('creation_date'),
                    'file_transmission_date': file_info.get('transmission_date'),
                })
            
            works_data.append(work_record)
            
            # Writers data
            for writer_idx, writer in enumerate(work.get('writers', [])):
                writer_record = {
                    'work_id': work_id,
                    'writer_sequence': writer_idx + 1,
                    **writer
                }
                writers_data.append(writer_record)
            
            # Publishers data
            for pub_idx, publisher in enumerate(work.get('publishers', [])):
                publisher_record = {
                    'work_id': work_id,
                    'publisher_sequence': pub_idx + 1,
                    **publisher
                }
                publishers_data.append(publisher_record)
            
            # Alternate titles data
            for alt_idx, alt_title in enumerate(work.get('alternate_titles', [])):
                alt_record = {
                    'work_id': work_id,
                    'alternate_title_sequence': alt_idx + 1,
                    **alt_title
                }
                alt_titles_data.append(alt_record)
        
        # Create CSV files
        base_name = input_path.stem
        
        # Works CSV
        if works_data:
            works_df = pd.DataFrame(works_data)
            works_file = output_path / f"{base_name}_works.csv"
            works_df.to_csv(works_file, index=False)
            output_files.append(works_file)
            logger.info(f"Created works CSV: {works_file} ({len(works_df)} rows)")
        
        # Writers CSV
        if writers_data:
            writers_df = pd.DataFrame(writers_data)
            writers_file = output_path / f"{base_name}_writers.csv"
            writers_df.to_csv(writers_file, index=False)
            output_files.append(writers_file)
            logger.info(f"Created writers CSV: {writers_file} ({len(writers_df)} rows)")
        
        # Publishers CSV
        if publishers_data:
            publishers_df = pd.DataFrame(publishers_data)
            publishers_file = output_path / f"{base_name}_publishers.csv"
            publishers_df.to_csv(publishers_file, index=False)
            output_files.append(publishers_file)
            logger.info(f"Created publishers CSV: {publishers_file} ({len(publishers_df)} rows)")
        
        # Alternate titles CSV
        if alt_titles_data:
            alt_titles_df = pd.DataFrame(alt_titles_data)
            alt_titles_file = output_path / f"{base_name}_alternate_titles.csv"
            alt_titles_df.to_csv(alt_titles_file, index=False)
            output_files.append(alt_titles_file)
            logger.info(f"Created alternate titles CSV: {alt_titles_file} ({len(alt_titles_df)} rows)")
        
        return output_files
    
    def _create_summary_csv(
        self, 
        parsed_data: Dict[str, Any], 
        input_path: Path, 
        output_path: Path,
        include_metadata: bool
    ) -> List[Path]:
        """
        Create a summary CSV with high-level work information.
        
        Args:
            parsed_data: Parsed CWR data
            input_path: Path to input CWR file
            output_path: Output directory
            include_metadata: Whether to include metadata
            
        Returns:
            List containing path to the generated CSV file
        """
        works = self.parser.extract_works(parsed_data)
        summary_data = []
        
        for work in works:
            writers = work.get('writers', [])
            publishers = work.get('publishers', [])
            alt_titles = work.get('alternate_titles', [])
            
            # Create summary record
            summary_record = {
                'work_title': work.get('work_title'),
                'work_id': work.get('work_id'),
                'iswc': work.get('iswc'),
                'transaction_type': work.get('transaction_type'),
                'copyright_date': work.get('copyright_date'),
                'duration': work.get('duration'),
                'language_code': work.get('language_code'),
                'work_type': work.get('work_type'),
                'writer_count': len(writers),
                'publisher_count': len(publishers),
                'alternate_title_count': len(alt_titles),
            }
            
            # Add primary writer/publisher names
            if writers:
                summary_record['primary_writer'] = f"{writers[0].get('writer_first_name', '')} {writers[0].get('writer_last_name', '')}".strip()
            
            if publishers:
                summary_record['primary_publisher'] = publishers[0].get('publisher_name')
            
            # Add metadata if requested
            if include_metadata:
                file_info = self.parser.get_file_info(parsed_data)
                summary_record.update({
                    'file_sender_id': file_info.get('sender_id'),
                    'file_sender_name': file_info.get('sender_name'),
                    'file_creation_date': file_info.get('creation_date'),
                })
            
            summary_data.append(summary_record)
        
        # Create DataFrame and save to CSV
        if summary_data:
            df = pd.DataFrame(summary_data)
        else:
            # Create empty DataFrame with expected columns
            df = pd.DataFrame(columns=['work_title', 'transaction_type'])
        
        output_file = output_path / f"{input_path.stem}_summary.csv"
        df.to_csv(output_file, index=False)
        
        logger.info(f"Created summary CSV: {output_file} ({len(df)} rows)")
        return [output_file]
