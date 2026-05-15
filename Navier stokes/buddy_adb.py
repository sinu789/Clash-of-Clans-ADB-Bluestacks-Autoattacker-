import time
import random
import subprocess
import cv2
import numpy as np
import sys

# ---------------------------------------------------------
# ADB BOT CONFIGURATION
# ---------------------------------------------------------
# This allows you to pass the ADB port when starting the script!
DEVICE = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1:5555"

# Because we are bypassing BlueStacks keymaps, we need the actual
# X and Y screen coordinates for every button. 
# Fill these in using the "Show pointer location" tool in BlueStacks!

# Coordinates for deploying
VALKYRIE_COORDS = (488, 1308)  # Replaces 'h' (from screenshot)
HERO_SLOTS = [
    (820, 1320), (975, 1320), (1131, 1320), (1270, 1320)
] # Replaces '9', '0', '-', '='

SPELL_SLOTS = [
    (1458, 1335), (1618, 1335), (1788, 1341)
]

# Random spots on the map to drop troops (Replaces the '1'-'8' map clicks)
DROP_SPOTS = [
    (82, 917), (254, 1036), (313, 315), (126, 454),
    (2367, 938), (2552, 786), (416, 315), (2133, 269)
]

# Attack sequence coordinates
ATTACK_SEQUENCE_COORDS = [
    (183, 1259), # "Attack!" button from home screen
    (416, 1062), # "Find a Match" button
    (2293, 1291) # Final "Attack!" confirmation button
]

# Return sequence coordinates (Surrender -> Okay -> Return Home)
RETURN_SEQUENCE_COORDS = [
    (193, 1139), # "End Battle" / Surrender button
    (1534, 948), # "Okay" confirmation button
    (1286, 1221) # "Return Home" button
]

CONFIDENCE = 0.45

# ---------------------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------------------
def adb_tap(x, y):
    """Sends a tap directly to the Android instance in the background."""
    subprocess.run(["adb", "-s", DEVICE, "shell", "input", "tap", str(x), str(y)])

def adb_screenshot():
    """Takes a screenshot from Android memory and returns it as an OpenCV image."""
    result = subprocess.run(["adb", "-s", DEVICE, "exec-out", "screencap", "-p"], capture_output=True)
    if not result.stdout:
        return None
    image_array = np.frombuffer(result.stdout, np.uint8)
    img = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    return img

def locate_image_adb(template_path, haystack_img, confidence=0.7):
    """Matches an image against the ADB screenshot using OpenCV."""
    if haystack_img is None:
        return False
        
    template = cv2.imread(template_path, cv2.IMREAD_COLOR)
    if template is None:
        print(f"Debug: Could not load image file {template_path}")
        return False
        
    # Standard template matching
    result = cv2.matchTemplate(haystack_img, template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, _ = cv2.minMaxLoc(result)
    
    if max_val > 0.4:
        print(f"Debug: {template_path} matched with confidence {max_val:.2f} (Needs {confidence})")
        
    return max_val >= confidence

# ---------------------------------------------------------
# BOT LOGIC
# ---------------------------------------------------------
def deploy_troops_and_heroes():
    print("Equipping Valkyries...")
    adb_tap(*VALKYRIE_COORDS)
    time.sleep(0.1)
    
    print("Deploying Valkyries...")
    # Drop Valkyries across the drop spots (Changed to 42 to ensure all 40 are dropped)
    for _ in range(50):
        spot = random.choice(DROP_SPOTS)
        adb_tap(*spot)
        time.sleep(0.05) # Give ADB a tiny break so it registers all taps!
            
    print("Valkyries deployed. Waiting 1 second...")
    time.sleep(1)
    
    print("Deploying heroes...")
    for hero_coords in HERO_SLOTS:
        # 1. Select hero
        adb_tap(*hero_coords)
        
        # 2. Tap a random spot to drop the hero
        spot = random.choice(DROP_SPOTS)
        adb_tap(*spot)
        print(f"Dropped hero at {spot}")
        
        # 3. Wait 0.05s after hero is dropped
        time.sleep(0.05)
        
        # 4. Tap the hero key again to activate ability right away
        adb_tap(*hero_coords)
        print("Activated ability for hero")
        
    print("Deploying spells...")
    for spell_slot in SPELL_SLOTS:
        adb_tap(*spell_slot)
        time.sleep(0.1)
        # Drop each spell 3 times in random spots just to use them up
        for _ in range(3):
            spot = random.choice(DROP_SPOTS)
            adb_tap(*spot)
            time.sleep(0.1)
        
    print("All troops, heroes, and spells deployed!")

def run_bot():
    # Make sure we are connected to ADB
    print(f"Connecting to ADB ({DEVICE})...")
    subprocess.run(["adb", "connect", DEVICE])
    print("Connected! Bot is now running entirely in the background.")
    print("You can minimize BlueStacks and use your mouse normally!")
    
    attack_images = ['Attack.png', 'Attack_Retina.png']
    end_images = ['End.png', 'End_Retina.png']
    return_images = ['Return.png', 'Return_Retina.png']
    
    last_sanity_check = time.time()
    
    while True:
        # 1. Grab a fresh screenshot from the emulator (works while minimized!)
        screen = adb_screenshot()
        if screen is None:
            time.sleep(0.1)
            continue
        
        # 2. Check if Attack button is visible
        attack_detected = False
        for img in attack_images:
            if locate_image_adb(img, screen, confidence=CONFIDENCE):
                attack_detected = True
                break
                
        if attack_detected:
            print("Attack button detected! Initiating attack sequence...")
            for coords in ATTACK_SEQUENCE_COORDS:
                adb_tap(*coords)
                time.sleep(2.5) # Wait for the matchmaking menu to pop up!
            time.sleep(5)  # Wait for transition into battle
            
        # 3. Check if End button is visible (battle started)
        battle_started = False
        for img in end_images:
            if locate_image_adb(img, screen, confidence=CONFIDENCE):
                battle_started = True
                break
                
        if battle_started:
            print("Battle started! Initiating deployment sequence...")
            deploy_troops_and_heroes()
            
            print("Deployment complete. Waiting for 'Return' button...")
            wait_start = time.time()
            max_wait_time = 60 # Farm wait time: end battle after 60s
            
            while time.time() - wait_start < max_wait_time:
                screen = adb_screenshot() # Get fresh screenshot inside the wait loop
                if screen is None:
                    time.sleep(0.5)
                    continue
                
                # Check for Return button
                return_detected = False
                for img in return_images:
                    if locate_image_adb(img, screen, confidence=CONFIDENCE):
                        return_detected = True
                        break
                        
                if return_detected:
                    print("'Return' button detected. Ending battle.")
                    break
                    
                # Check for Attack button (sanity check) every 5 seconds
                if time.time() - last_sanity_check > 5:
                    attack_detected_sanity = False
                    for img in attack_images:
                        if locate_image_adb(img, screen, confidence=CONFIDENCE):
                            attack_detected_sanity = True
                            break
                            
                    if attack_detected_sanity:
                        print("'Attack' button detected. Already returned home.")
                        break
                        
                    last_sanity_check = time.time()
                
                time.sleep(0.1)
            
            print("Ending battle and returning home...")
            for coords in RETURN_SEQUENCE_COORDS:
                adb_tap(*coords)
                time.sleep(2.0)
                
            # Tap it one more time just to be absolutely sure
            adb_tap(*RETURN_SEQUENCE_COORDS[-1])
            time.sleep(1.0)
                
            print("Returned home. Resuming scanning...")
            time.sleep(2)
            
        time.sleep(0.1)

if __name__ == "__main__":
    run_bot()
