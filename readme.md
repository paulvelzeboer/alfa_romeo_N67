
# N67 Project

This project parses and analyzes binary dumps from an N67 device using a Kaitai Struct format and a Python script.

## How the Code Works

### Overview
- The `.ksy` file (`N67.ksy`) describes the binary structure of the N67 dump using Kaitai Struct YAML.
- The Python script (`N67.py`) implements a parser for this format and extracts meaningful fields and derived values.
- The script prints a summary of the parsed data, including key codes, rolling codes, and other device state information.

### Main Components

#### 1. Kaitai Struct YAML (`N67.ksy`)
- Defines the binary layout: fields, sizes, and types.
- Includes derived fields ("instances") such as `locked`, `keys_loaded`, and `alarm_unlock_code`.
- The `key` type includes a custom calculation for the `code` field using bitwise operations.

#### 2. Python Script (`N67.py`)
- Contains dataclasses `Key` and `N67Dump` to represent parsed data.
- Implements the same logic as the `.ksy` file for derived fields and key code calculation.
- The `N67Dump.parse()` method reads a 128-byte binary file and extracts all fields according to the format.
- Derived properties (like `locked`, `keys_loaded`, etc.) are implemented as Python properties for easy access.
- The script prints a summary of the parsed dump, including:
   - Lock status
   - Number of keys loaded
   - Next key address
   - Door opening count
   - Rolling codes (original and present)
   - All key values and their calculated codes
   - The alarm unlock code (if available)
   - Hex dumps of unknown regions for further inspection

#### 3. Usage
- Run the script with a binary dump file:
   ```zsh
   python N67.py dump.bin
   ```
- The script will output a summary to the console.
- You can inspect unknown regions in hex for reverse engineering or debugging.

### Example Output
```
=== n67_dump ===
Locked: True (locked_bits=0x00)
Keys loaded in N67: 3
Next key address: 10
Door opening count: 5
Rolling code (original): 0x12345678
Rolling code (present):  0x9ABCDEF0

Key[0]: value=0xDEADBEEF  code=1234
Key[1]: value=0xFEEDFACE  code=5678
...

Alarm unlock code -> Key[2]: value=0xFEEDFACE, code=0x5678

-- Unknown blocks (hex) --
unknown_1 (4):  00 01 02 03
...
```

## Requirements
- Python 3.x
- (Optional) Kaitai Struct compiler for generating parsers from `.ksy`


## Special Thanks
Special thanks to [theozaurus.com](http://theozaurus.com/) for inspiration and resources.

## License
Specify your license here.
