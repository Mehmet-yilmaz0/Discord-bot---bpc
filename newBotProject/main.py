"""
Main entry point for DenetmenBot
"""
import os
from dotenv import load_dotenv
from core.DenetmenBot import DenetmenBot

# Load environment variables
load_dotenv()

def main():
    """Main function"""
    token = os.getenv("DISCORD_TOKEN")
    
    if not token:
        print("❌ DISCORD_TOKEN bulunamadı!")
        print("Lütfen .env dosyasında DISCORD_TOKEN tanımlayın.")
        return
    
    # Create and run bot
    bot = DenetmenBot(token)
    
    try:
        bot.run()
    except KeyboardInterrupt:
        print("\n⚠️ Bot durduruldu")
    except Exception as e:
        print(f"❌ Bot hatası: {e}")

if __name__ == "__main__":
    main()
