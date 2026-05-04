import csv
import time
from telethon.sync import TelegramClient
from telethon.tl.functions.channels import InviteToChannelRequest
from telethon.tl.types import InputPeerUser

# --- Credentials ---
API_ID = 1234567 
API_HASH = 'your_api_hash'
PHONE = '+1234567890'

client = TelegramClient('session_name', API_ID, API_HASH)

def run_process():
    client.connect()
    if not client.is_user_authorized():
        client.send_code_request(PHONE)
        client.sign_in(PHONE, input('Enter the code: '))

    # --- STEP 1: SCRAPE ---
    source_name = input("Enter Source Group Username (without @): ")
    source_entity = client.get_entity(source_name)
    
    print(f"Scraping members from {source_name}...")
    participants = client.get_participants(source_entity, aggressive=True)
    
    with open('members.csv', 'w', encoding='UTF-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'hash'])
        for user in participants:
            writer.writerow([user.id, user.access_hash])
    
    print(f"Scraped {len(participants)} members successfully.")

    # --- STEP 2: ADD ---
    target_name = input("\nEnter Target Group Username (without @): ")
    target_entity = client.get_entity(target_name)
    
    print(f"Starting addition to {target_name} with 3s delay...")
    
    with open('members.csv', 'r', encoding='UTF-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                user_to_add = InputPeerUser(int(row['id']), int(row['hash']))
                client(InviteToChannelRequest(target_entity, [user_to_add]))
                print(f"Successfully added User ID: {row['id']}")
            
            except Exception as e:
                print(f"Could not add {row['id']}. Error: {e}")
                if "FloodWaitError" in str(e):
                    print("Telegram Flood Limit hit. Account restricted.")
                    break
            
            # --- The 3-second delay ---
            time.sleep(3)

if __name__ == "__main__":
    run_process()
