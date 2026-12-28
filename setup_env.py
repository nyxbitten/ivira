# Ivira - LM Studio Configuration
# This script helps you configure your .env file with the correct LM Studio port

import os
import sys

def get_lm_studio_port():
    """Try to find the LM Studio server port"""
    ports_to_check = [3000, 3001, 3002, 56883]
    
    for port in ports_to_check:
        import socket
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('localhost', port))
            if result == 0:
                print(f"✅ Found LM Studio server on port {port}")
                return port
        except:
            pass
        finally:
            sock.close()
    
    print("⚠️  No LM Studio server found on common ports")
    return None

def create_env_file(port):
    """Create .env file with LM Studio configuration"""
    env_content = """# Ivira Configuration
# Copy this file to .env and fill in your values

# LM Studio gRPC Server Connection
LM_STUDIO_HOST=localhost
LM_STUDIO_PORT={port}

# Qwen Model Path (where Qwen 3.5 is stored on your system)
# Example: C:\\Users\\YourName\\.lmstudio\\models\\unsloth\\Qwen3.5-4B-GGUF\\Qwen3.5-4B-UD-Q6_K_XL.gguf
QWEN_MODEL_PATH=C:\\Users\\merio\\.lmstudio\\models\\unsloth\\Qwen3.5-4B-GGUF\\Qwen3.5-4B-UD-Q6_K_XL.gguf

# Optional: API Key for web search (leave empty for free DuckDuckGo)
DUCKDUCKGO_API_KEY=

# Application Settings
APP_NAME=Ivira
APP_VERSION=0.1.0
DEBUG=true
""".format(port=port)
    
    with open('.env', 'w', encoding='utf-8') as f:
        f.write(env_content)
    
    print("\n✅ Created .env file")
    print("\nNext, open .env in a text editor and verify the paths are correct")
    print("Then run: python -m venv .venv")
    print("Then: .venv\\Scripts\\activate")
    print("Then: pip install -r requirements.txt")

if __name__ == "__main__":
    print("Ivira - LM Studio Configuration Helper")
    print("=" * 40)
    
    port = get_lm_studio_port()
    
    if port:
        create_env_file(port)
    else:
        print("Manual configuration:")
        print("1. Find the port in LM Studio (look for 'Server: localhost:PORT')")
        print("2. Update this file with the correct port")
        print("3. Update the QWEN_MODEL_PATH with your actual model path")