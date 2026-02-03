# test_api_key.py
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
print(f"API Key present: {'Yes' if api_key else 'No'}")
print(f"Key starts with: {api_key[:10] if api_key else 'N/A'}")

if api_key:
    client = OpenAI(api_key=api_key)
    
    try:
        # Test with a simple call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say 'API is working'"}],
            max_tokens=10,
        )
        
        result = response.choices[0].message.content
        print(f"✅ SUCCESS! Response: {result}")
        print(f"✅ Your API key is VALID and has QUOTA")
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ ERROR: {error_msg}")
        
        if "insufficient_quota" in error_msg:
            print("\n🔧 SOLUTION:")
            print("1. Visit: https://platform.openai.com/account/billing")
            print("2. Click 'Add payment method'")
            print("3. Enter credit card details")
            print("4. You'll get $5 free credit immediately")
        elif "invalid_api_key" in error_msg:
            print("\n🔧 SOLUTION:")
            print("1. Visit: https://platform.openai.com/api-keys")
            print("2. Create a new API key")
            print("3. Update your .env file")