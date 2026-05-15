#!/bin/bash

echo "Force quitting all running Clash bots..."
pkill -9 -f buddy_adb.py

echo "Closing all Terminal windows..."
osascript -e 'tell application "Terminal" to quit'

echo "All bots stopped and windows closed!"
