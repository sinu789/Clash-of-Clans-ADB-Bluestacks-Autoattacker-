#!/bin/bash

# List all your BlueStacks ADB ports here!
# Just add a new line for each new instance you create.
INSTANCES=(
  "127.0.0.1:5555"
  "127.0.0.1:5645"
  "127.0.0.1:5655"
  "127.0.0.1:5665"
  "127.0.0.1:5675"
)

# Loop through each IP and try to connect
for ip in "${INSTANCES[@]}"
do
  echo "Checking instance $ip..."
  
  # Try to connect via ADB first
  OUTPUT=$(adb connect $ip 2>&1)
  
  # If it connected successfully or is already connected, launch the bot window
  if [[ "$OUTPUT" == *"connected"* || "$OUTPUT" == *"already"* ]]; then
    echo "Successfully connected to $ip. Launching bot..."
    osascript -e "tell application \"Terminal\" to do script \"cd \\\"/Users/alexvaldez/Desktop/Navier stokes\\\" && python3 buddy_adb.py $ip\""
  else
    echo "Instance $ip refused connection. Skipping window launch."
  fi
done
