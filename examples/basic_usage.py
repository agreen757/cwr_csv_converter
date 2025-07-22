#!/usr/bin/env python3
"""
Basic usage example for the CWR CSV Converter.

This script demonstrates how to use the CWR CSV Converter both
programmatically and via the command line interface.
"""

from pathlib import Path
from cwr_csv_converter import CWRConverter, CWRParser

def main():
    """Demonstrate basic usage of the CWR CSV Converter."""
    
    # Path to the example CWR file
    cwr_file = Path(__file__).parent / "CW250015LYS_000.V22"
    output_dir = Path(__file__).parent / "output"
    
    print("CWR CSV Converter - Basic Usage Example")
    print("=" * 40)
    
    # Ensure output directory exists
    output_dir.mkdir(exist_ok=True)
    
    # Example 1: Basic conversion using the API
    print("\n1. Basic API Usage:")
    print(f"   Converting: {cwr_file.name}")
    
    try:
        converter = CWRConverter()
        output_files = converter.convert_file(
            input_file=cwr_file,
            output_dir=output_dir,
            output_format="flat",
            include_metadata=True
        )
        
        print(f"   Generated {len(output_files)} file(s):")
        for file_path in output_files:
            print(f"   - {file_path.name}")
    
    except Exception as e:
        print(f"   Error: {str(e)}")
    
    # Example 2: Working with parsed data directly
    print("\n2. Working with Parsed Data:")
    
    try:
        parser = CWRParser()
        parsed_data = parser.parse_file(cwr_file)
        
        # Get file information
        file_info = parser.get_file_info(parsed_data)
        print(f"   File sender: {file_info.get('sender_name', 'Unknown')}")
        print(f"   Creation date: {file_info.get('creation_date', 'Unknown')}")
        
        # Extract works
        works = parser.extract_works(parsed_data)
        print(f"   Works found: {len(works)}")
        
        if works:
            first_work = works[0]
            print(f"   First work title: {first_work.get('work_title', 'Unknown')}")
            print(f"   Writers: {len(first_work.get('writers', []))}")
            print(f"   Publishers: {len(first_work.get('publishers', []))}")
    
    except Exception as e:
        print(f"   Error: {str(e)}")
    
    # Example 3: Different output formats
    print("\n3. Different Output Formats:")
    
    formats = ["flat", "structured", "summary"]
    
    for fmt in formats:
        try:
            print(f"   Converting to {fmt} format...")
            converter = CWRConverter()
            output_files = converter.convert_file(
                input_file=cwr_file,
                output_dir=output_dir,
                output_format=fmt,
                include_metadata=False
            )
            print(f"   Generated {len(output_files)} file(s) for {fmt} format")
        
        except Exception as e:
            print(f"   Error with {fmt} format: {str(e)}")
    
    print("\n4. Command Line Usage Examples:")
    print("   # Basic conversion:")
    print(f"   cwr-to-csv {cwr_file}")
    print()
    print("   # Structured format with custom output:")
    print(f"   cwr-to-csv {cwr_file} --out=./output --format=structured")
    print()
    print("   # Summary without metadata:")
    print(f"   cwr-to-csv {cwr_file} --format=summary --no-metadata")
    print()
    print("   # Validate file:")
    print(f"   cwr-to-csv validate {cwr_file}")
    print()
    print("   # Get file information:")
    print(f"   cwr-to-csv info {cwr_file}")
    
    print(f"\nOutput files saved to: {output_dir}")
    print("Example completed successfully!")

if __name__ == "__main__":
    main()