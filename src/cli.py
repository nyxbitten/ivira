"""
Ivira CLI - Command Line Interface for the AI Assistant
"""
import sys
import os
from dotenv import load_dotenv

# Add the project folder to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def main():
    load_dotenv()
    
    print("=" * 60)
    print("🤖 Ivira AI Assistant - CLI Mode")
    print("=" * 60)
    
    # Check LM Studio connection
    from src.core.assistant import IviraAssistant
    from src.modules.web_search import WebSearchModule
    
    config = {
        'LM_STUDIO_HOST': os.getenv('LM_STUDIO_HOST', 'localhost'),
        'LM_STUDIO_PORT': os.getenv('LM_STUDIO_PORT', '3000'),
        'QWEN_MODEL_PATH': os.getenv('QWEN_MODEL_PATH', ''),
        'DUCKDUCKGO_API_KEY': os.getenv('DUCKDUCKGO_API_KEY', ''),
        'APP_NAME': os.getenv('APP_NAME', 'Ivira')
    }
    
    assistant = IviraAssistant(config)
    web_search = WebSearchModule(config)
    
    lm_status = assistant.lm_client.get_status()
    
    if lm_status['status'] == 'connected':
        print(f"\n✅ LM Studio is connected!")
        print(f"   Model: {lm_status.get('model_path', 'Unknown')}")
    else:
        print(f"\n❌ LM Studio is NOT connected!")
        print(f"   Error: {lm_status.get('error', 'Unknown error')}")
        return 1
    
    # Show status
    print("\n📊 System Status:")
    print(f"  Name: {config['APP_NAME']}")
    print(f"  Port: {config['LM_STUDIO_PORT']}")
    print(f"  Model Loaded: {lm_status.get('model_loaded', False)}")
    
    # Main CLI loop
    print("\n📝 Type your message (or 'help' for commands):")
    
    while True:
        try:
            user_input = input("\n> ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'help':
                print("\nCommands:")
                print("  help          - Show this help message")
                print("  status        - Show system status")
                print("  search [query] - Search the web")
                print("  clear         - Clear conversation")
                print("  exit          - Exit CLI")
                print()
                continue
            
            elif user_input.lower() == 'exit':
                print("\nGoodbye!")
                break
            
            elif user_input.lower() == 'clear':
                print("\nConversation cleared.")
                continue
            
            elif user_input.lower() == 'status':
                print("\n📊 System Status:")
                print(f"  Name: {config['APP_NAME']}")
                print(f"  LM Studio: {lm_status['status']}")
                print(f"  Model Loaded: {lm_status.get('model_loaded', False)}")
                continue
            
            elif user_input.lower().startswith('search '):
                query = user_input[7:].strip()
                if not query:
                    print("Error: Please provide a search query")
                    continue
                
                print(f"\n🔍 Searching: {query}")
                result = web_search.search(query)
                
                if result['success']:
                    print(f"\n✅ Found {len(result['results'])} results")
                    for i, citation in enumerate(result['citations'][:3], 1):
                        print(f"\n{i}. {citation['title']}")
                        print(f"   {citation['url']}")
                        print(f"   {citation['snippet']}")
                else:
                    print(f"❌ Search failed: {result.get('error', 'Unknown error')}")
                continue
            
            else:
                # Regular chat
                print(f"\n📝 User: {user_input}")
                response = assistant.chat(user_input)
                
                if response['success']:
                    print(f"\n🤖 Ivira: {response['response']}")
                    
                    if response.get('citations'):
                        print("\n📚 Sources:")
                        for citation in response['citations'][:3]:
                            print(f"  [{citation['title']}]({citation['url']})")
                else:
                    print(f"\n❌ Error: {response.get('error', 'Unknown error')}")
        
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    sys.exit(main())