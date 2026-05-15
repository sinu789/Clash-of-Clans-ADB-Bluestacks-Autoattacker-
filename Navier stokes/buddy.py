import time
import random
import pyautogui

# Bot configured to deploy troops and heroes when entering a battle.
# Skips the previous OCR/automated searching logic.

CONFIDENCE = 0.7
pyautogui.PAUSE = 0.05  # Speed up pyautogui actions, but leave enough delay for game engine

def deploy_troops_and_heroes():
    print("Equipping Valkyries (pressing 'h')...")
    pyautogui.press('h')
    time.sleep(0.1)
    
    print("Deploying troops...")
    
    troops = ['1', '2', '3', '4', '5', '6', '7', '8']
    drop_spots = ['1', '2', '3', '4', '5', '6', '7', '8']
    
    # Deploy troops (1-8)
    for troop in troops:
        # Select the troop
        pyautogui.press(troop)
        # Drop the troop in multiple random spots
        for _ in range(4):
            spot = random.choice(drop_spots)
            pyautogui.press(spot)
            
    print("Troops deployed. Waiting 1 second...")
    time.sleep(1)
    
    print("Deploying heroes...")
    heroes = ['9', '0', '-', '=']
    
    for hero in heroes:
        # 1. Select hero
        pyautogui.press(hero)
        
        # 2. Press a random 1-8 key to drop the hero
        spot = random.choice(drop_spots)
        pyautogui.press(spot)
        print(f"Dropped hero {hero} at spot {spot}")
        
        # 3. Wait 0.05s after hero is dropped
        time.sleep(0.05)
        
        # 4. Press the hero key again to activate ability right away
        pyautogui.press(hero)
        print(f"Activated ability for hero {hero}")
        
    print("All troops and heroes deployed!")

def run_bot():
    print("Bot is running. Waiting for 'End.png' or 'End_Retina.png' to appear on screen...")
    
    end_images = ['End.png', 'End_Retina.png']
    attack_images = ['Attack.png', 'Attack_Retina.png']
    
    while True:
        attack_detected = False
        for img in attack_images:
            try:
                if pyautogui.locateOnScreen(img, confidence=CONFIDENCE):
                    attack_detected = True
                    break
            except Exception:
                pass
                
        if attack_detected:
            print("Attack button detected! Initiating attack sequence...")
            for key in ['space', 'g', 'i']:
                pyautogui.press(key)
                time.sleep(0.5)
            time.sleep(3)  # Wait for transition into battle
            
        battle_started = False
        for img in end_images:
            try:
                if pyautogui.locateOnScreen(img, confidence=CONFIDENCE):
                    battle_started = True
                    break
            except Exception:
                pass
                
        if battle_started:
            print("Battle started! ('End.png' or 'End_Retina.png' detected). Initiating deployment sequence...")
            deploy_troops_and_heroes()
            
            print("Deployment complete. Waiting for 'Return' button or timeout before ending battle...")
            wait_start = time.time()
            max_wait_time = 45  # maximum wait time in seconds
            return_images = ['Return.png', 'Return_Retina.png']
            
            while time.time() - wait_start < max_wait_time:
                # Check if Return button is visible
                return_detected = False
                for img in return_images:
                    try:
                        if pyautogui.locateOnScreen(img, confidence=CONFIDENCE):
                            return_detected = True
                            break
                    except Exception:
                        pass
                
                if return_detected:
                    print("'Return' button detected. Ending battle.")
                    break
                    
                # Check if Attack button is visible
                attack_detected_sanity = False
                for img in attack_images:
                    try:
                        if pyautogui.locateOnScreen(img, confidence=CONFIDENCE):
                            attack_detected_sanity = True
                            break
                    except Exception:
                        pass
                
                if attack_detected_sanity:
                    print("'Attack' button detected. Already returned home.")
                    break
                
                time.sleep(0.5)
            
            print("Ending battle and returning home...")
            for key in ['j', 'm', ',']:
                pyautogui.press(key)
                time.sleep(0.2)
                
            print("Returned home. Resuming scanning...")
            time.sleep(2)
            
        time.sleep(0.5)

if __name__ == "__main__":
    # Ensure a delay to stop the script easily by moving mouse to corner (failsafe)
    pyautogui.FAILSAFE = True
    
    run_bot()
