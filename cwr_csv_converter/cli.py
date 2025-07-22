"""
Command-line interface for the CWR to CSV converter.

This module provides a command-line interface using Click for converting
CWR files to various CSV formats.
"""

import logging
import sys
from pathlib import Path
from typing import Optional

import click

from .converter import CWRConverter, CWRConversionError
from .new_parser import CWRParseError, NewCWRParser

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


@click.command()
@click.argument('input_file', type=click.Path(exists=True, path_type=Path))
@click.option(
    '--out', 
    type=click.Path(path_type=Path),
    help='Output directory for CSV files (default: current directory)'
)
@click.option(
    '--format',
    'output_format',
    type=click.Choice(['flat', 'structured', 'summary'], case_sensitive=False),
    default='flat',
    help='Output CSV format (default: flat)'
)
@click.option(
    '--no-metadata',
    is_flag=True,
    help='Exclude file metadata from output'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='Enable verbose logging'
)
@click.option(
    '--quiet', '-q',
    is_flag=True,
    help='Suppress output except errors'
)
@click.version_option(version='0.1.0', prog_name='CWR CSV Converter')
def main(
    input_file: Path,
    out: Optional[Path],
    output_format: str,
    no_metadata: bool,
    verbose: bool,
    quiet: bool
) -> None:
    """
    Convert Common Works Registration (CWR) files to CSV format.
    
    INPUT_FILE: Path to the CWR file to convert
    
    Examples:
    
        # Convert CWR file to flat CSV in current directory
        cwr-to-csv my_works.cwr
        
        # Convert to structured format with specific output directory
        cwr-to-csv my_works.cwr --out=/path/to/output --format=structured
        
        # Convert to summary format without metadata
        cwr-to-csv my_works.cwr --format=summary --no-metadata
    """
    # Configure logging based on verbosity flags
    if quiet:
        logging.getLogger().setLevel(logging.ERROR)
    elif verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    else:
        logging.getLogger().setLevel(logging.INFO)
    
    # Set output directory
    output_dir = out or Path.cwd()
    
    try:
        # Validate input file
        if not input_file.is_file():
            click.echo(f"Error: '{input_file}' is not a valid file", err=True)
            sys.exit(1)
        
        # Check if input file has expected extension (optional warning)
        if input_file.suffix.lower() not in ['.cwr', '.txt', '.v22']:
            click.echo(f"Warning: Input file '{input_file}' may not be a CWR file "
                      f"(expected .cwr or .txt or .v22 extension)", err=True)
        
        # Create output directory if it doesn't exist
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize converter
        converter = CWRConverter()
        
        # Display conversion info
        if not quiet:
            click.echo(f"Converting: {input_file}")
            click.echo(f"Output directory: {output_dir}")
            click.echo(f"Output format: {output_format}")
            click.echo(f"Include metadata: {not no_metadata}")
        
        # Perform conversion
        output_files = converter.convert_file(
            input_file=input_file,
            output_dir=output_dir,
            output_format=output_format.lower(),
            include_metadata=not no_metadata
        )
        
        # Display results
        if not quiet:
            click.echo(f"\nConversion completed successfully!")
            click.echo(f"Generated {len(output_files)} CSV file(s):")
            for file_path in output_files:
                click.echo(f"  - {file_path}")
        
    except (CWRParseError, CWRConversionError) as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)
    
    except FileNotFoundError as e:
        click.echo(f"Error: File not found - {str(e)}", err=True)
        sys.exit(1)
    
    except PermissionError as e:
        click.echo(f"Error: Permission denied - {str(e)}", err=True)
        sys.exit(1)
    
    except KeyboardInterrupt:
        click.echo("\nOperation cancelled by user", err=True)
        sys.exit(1)
    
    except Exception as e:
        if verbose:
            logger.exception("Unexpected error occurred")
        click.echo(f"Unexpected error: {str(e)}", err=True)
        sys.exit(1)


@click.group()
def cli():
    """CWR CSV Converter - Convert Common Works Registration files to CSV format."""
    pass


@click.command()
@click.argument('input_file', type=click.Path(exists=True, path_type=Path))
def validate(input_file: Path) -> None:
    """
    Validate a CWR file without converting it.
    
    INPUT_FILE: Path to the CWR file to validate
    """
    try:
        from .new_parser import NewCWRParser
        
        parser = NewCWRParser()
        parsed_data = parser.parse_file(input_file)
        works = parser.extract_works(parsed_data)
        file_info = parser.get_file_info(parsed_data)
        
        click.echo(f"✓ CWR file is valid: {input_file}")
        click.echo(f"  File sender: {file_info.get('sender_name', 'Unknown')}")
        click.echo(f"  Creation date: {file_info.get('creation_date', 'Unknown')}")
        click.echo(f"  Works found: {len(works)}")
        
    except (CWRParseError, CWRConversionError) as e:
        click.echo(f"✗ CWR file validation failed: {str(e)}", err=True)
        sys.exit(1)
    
    except Exception as e:
        click.echo(f"✗ Unexpected error during validation: {str(e)}", err=True)
        sys.exit(1)


@click.command()
@click.argument('input_file', type=click.Path(exists=True, path_type=Path))
def info(input_file: Path) -> None:
    """
    Display information about a CWR file.
    
    INPUT_FILE: Path to the CWR file to analyze
    """
    try:
        from .new_parser import NewCWRParser
        
        parser = NewCWRParser()
        parsed_data = parser.parse_file(input_file)
        works = parser.extract_works(parsed_data)
        file_info = parser.get_file_info(parsed_data)
        
        click.echo(f"CWR File Information: {input_file}")
        click.echo("=" * 50)
        
        # File information
        click.echo("File Details:")
        click.echo(f"  Sender ID: {file_info.get('sender_id', 'Unknown')}")
        click.echo(f"  Sender Name: {file_info.get('sender_name', 'Unknown')}")
        click.echo(f"  Creation Date: {file_info.get('creation_date', 'Unknown')}")
        click.echo(f"  Creation Time: {file_info.get('creation_time', 'Unknown')}")
        click.echo(f"  Character Set: {file_info.get('character_set', 'Unknown')}")
        
        # Works summary
        click.echo(f"\nWorks Summary:")
        click.echo(f"  Total Works: {len(works)}")
        
        if works:
            transaction_types = {}
            total_writers = 0
            total_publishers = 0
            
            for work in works:
                tx_type = work.get('transaction_type', 'Unknown')
                transaction_types[tx_type] = transaction_types.get(tx_type, 0) + 1
                total_writers += len(work.get('writers', []))
                total_publishers += len(work.get('publishers', []))
            
            click.echo(f"  Total Writers: {total_writers}")
            click.echo(f"  Total Publishers: {total_publishers}")
            click.echo("  Transaction Types:")
            for tx_type, count in transaction_types.items():
                click.echo(f"    {tx_type}: {count}")
        
    except (CWRParseError, CWRConversionError) as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)
    
    except Exception as e:
        click.echo(f"Unexpected error: {str(e)}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
