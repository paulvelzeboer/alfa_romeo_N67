# How to Dump N67 Memory Contents

This guide explains how to extract and decode the memory contents from an Alfa Romeo N67 central locking receiver module, based on instructions from [theozaurus.com](http://theozaurus.com/projects/n67_hardware.html).

## Tools and Materials Needed
- 3mm hex key
- Phillips screwdriver (PH1)
- 8-pin SOIC test clip (e.g., 3M 923650-08 or Pomona 5250)
- EEPROM reader capable of reading a 93LC46B (e.g., GQ-4X)
- Multimeter


## Steps

### 1. Remove the N67 from the Car
The N67 is located behind the cabin lights.

![N67 location](images/n67_location.jpg)

Use a flat-head screwdriver to pry open the unit at the notch on the right.
Disconnect the lights and set them aside.
Remove the two hex cap screws to drop the plastic frame.
Unplug the N67 from the wiring harness.
Flip the unit over and remove the three Phillips screws to access the PCB.
Carefully pry back the plastic clips to remove the PCB from its case.


### 2. Attach an EEPROM Reader Using a Test Clip

Locate the 93LC46B EEPROM chip on the PCB:

![N67 PCB](images/n67_pcb.jpg)

Attach the SOIC test clip to the chip, ensuring a good connection. If needed, check continuity with a multimeter:

![N67 PCB highlighted](images/n67_pcb_highlighted.jpg)

Connect the test leads to the EEPROM reader (Pin 1: Pink, 4: Blue, 5: Green, 8: Yellow).
Ensure your software detects the EEPROM reader and configure it for 93LC46B.
Read the EEPROM contents. If the dump is all 0's or F's, check your connections.
Save the memory dump to a file.



### 3. Analyze the EEPROM Dump with N67.py

Use the provided `N67.py` script to analyze your EEPROM dump file and extract useful information, such as unlock codes and key data.

#### Steps:
1. Make sure you have Python 3 installed on your system.
2. Place your EEPROM dump file (e.g., `dump.bin`) in the same directory as `N67.py`.
3. Open a terminal and run:
	```sh
	python N67.py dump.bin
	```
4. The script will print a summary of the N67 memory contents, including:
	- Lock status
	- Number of keys loaded
	- Next key address
	- Door opening count
	- Rolling codes (original and present)
	- All key values and their calculated codes
	- The alarm unlock code (if available)
	- Hex dumps of unknown regions for further inspection

Refer to the `readme.md` for more details about the script output.


### 4. Reinstall the N67 and Enter the Unlock Code

Reassemble the PCB into its case and reinstall the unit in the car.
Reconnect all wiring and secure the frame and lights.

To enter the unlock code:

![Code card](images/code_card.png)

1. Press and hold the receiver button (small hole next to LED) for ~2 seconds (LED flashes).
2. Release the button; after ~2 seconds, the LED flashes once to prompt for the first digit.
3. Press the button the number of times for the first digit (e.g., 5 times for '5').
4. Wait ~2 seconds for the next prompt, then repeat for all four digits.
5. For a '0' digit, do not press the button—just wait for the next prompt.

LED feedback:
- Stays on: incorrect code or not present—repeat the process.
- Flashes: correct code—memory is open and ready for programming.

### 5. Add a New Key (Optional)
- Press and hold the receiver button (LED flashes).
- While holding, press the new key's transmitter button (its LED should flash once).
- The receiver LED will light continuously, indicating the code is memorized.
- Release the receiver button.

If you add a new key, repeat the dump and decode process to obtain the new unlock code if needed.

---

For more details and images, visit [theozaurus.com](http://theozaurus.com/projects/n67_hardware.html).
