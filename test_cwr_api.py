#!/usr/bin/env python3
"""Test script to verify CWR API functionality."""

import sys
from pathlib import Path

try:
    from cwr.parser.decoder.file import default_file_decoder
    from cwr.parser.encoder.cwrjson import JSONEncoder
    print("✓ Successfully imported CWR API")
except ImportError as e:
    print(f"✗ Failed to import CWR API: {e}")
    sys.exit(1)

# Test with the sample CWR file
cwr_file = Path("examples/CW250015LYS_000.V22")

if not cwr_file.exists():
    print(f"✗ CWR file not found: {cwr_file}")
    sys.exit(1)

print(f"✓ Found CWR file: {cwr_file}")

try:
    # Read the file content
    with open(cwr_file, 'r', encoding='latin-1') as f:
        content = f.read()
    
    print(f"✓ Read file content ({len(content)} characters)")
    
    # Print first few lines
    lines = content.split('\n')[:3]
    for i, line in enumerate(lines):
        print(f"  Line {i+1}: {line[:50]}...")
    
    # Prepare data for CWR API
    data = {
        'filename': cwr_file.name,
        'contents': content
    }
    
    print("✓ Prepared data dictionary")
    
    # Try to decode
    decoder = default_file_decoder()
    print("✓ Created decoder instance")
    
    parsed_data = decoder.decode(data)
    print("✓ Successfully decoded CWR file")
    
    # Try to encode to JSON
    encoder = JSONEncoder()
    json_data = encoder.encode(parsed_data)
    print("✓ Successfully encoded to JSON")
    
    print(f"✓ JSON data type: {type(json_data)}")
    
    if isinstance(json_data, str):
        print(f"✓ JSON data length: {len(json_data)} characters")
        print("✓ First 200 characters of JSON:")
        print(json_data[:200])
    else:
        print(f"✓ JSON data keys: {list(json_data.keys()) if hasattr(json_data, 'keys') else 'No keys'}")
    
except Exception as e:
    import traceback
    print(f"✗ Error during processing: {e}")
    print("Full traceback:")
    traceback.print_exc()