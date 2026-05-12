
import os
import sys
from openai import OpenAI
from dotenv import load_dotenv

# Load env vars
load_dotenv()

def test_openrouter_grounding():
    print("Testing OpenRouter Gemini Grounding...")
    
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("❌ OPENROUTER_API_KEY not found")
        return

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    
    model = "google/gemini-2.0-flash-exp:free"
    
    print(f"Model: {model}")
    print("Query: What is DeepSeek R1?")
    
    try:
        completion = client.chat.completions.create(
            extra_headers={
                "HTTP-Referer": "http://localhost:3000",
                "X-Title": "Deep Research Blog Tool",
            },
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": "What is DeepSeek R1? Please search the web and provide details."
                }
            ]
        )
        
        content = completion.choices[0].message.content
        print("\n--- Response ---")
        print(content)
        
        # Check for citation markers or signs of search
        if "http" in content or "DeepSeek" in content:
            print("\n✅ Response contains valid keywords/links (Need to manually verify if it was a real search)")
        else:
            print("\n⚠️ Response might be hallucinated or from training data.")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_openrouter_grounding()
