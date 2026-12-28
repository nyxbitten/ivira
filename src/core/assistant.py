"""
IVIRA - Core AI Assistant Module
Handles communication with LM Studio and manages conversation context
"""
import os
import json
import hashlib
from typing import List, Dict, Any, Optional
from datetime import datetime
from dotenv import load_dotenv
import httpx

# Load environment variables
load_dotenv()

class LMStudioClient:
    """Client for communicating with LM Studio HTTP API"""
    
    def __init__(self, config: Dict[str, str]):
        self.host = config.get('LM_STUDIO_HOST', 'localhost')
        self.port = int(config.get('LM_STUDIO_PORT', 3000))
        self.model_path = config.get('QWEN_MODEL_PATH', '')
        
    def get_model_path(self) -> str:
        """Get the full path to the model file"""
        return os.path.abspath(self.model_path)
    
    def is_model_loaded(self) -> bool:
        """Check if the model is loaded in LM Studio"""
        model_path = self.get_model_path()
        return os.path.exists(model_path)
    
    def pick_model(self) -> str:
        """Ask LM Studio which models it has, preferring a Qwen one"""
        try:
            data = httpx.get(f'http://{self.host}:{self.port}/v1/models', timeout=5).json()
            ids = [m['id'] for m in data['data'] if 'embed' not in m['id'].lower()]
            return next((i for i in ids if 'qwen' in i.lower()), ids[0])
        except Exception:
            return 'local-model'

    def get_status(self) -> Dict[str, Any]:
        """Get current status from LM Studio"""
        try:
            response = httpx.get(f'http://{self.host}:{self.port}/status', timeout=5)
            return {
                'status': 'connected',
                'port': self.port,
                'model_path': self.model_path,
                'model_loaded': self.is_model_loaded()
            }
        except Exception as e:
            return {
                'status': 'disconnected',
                'error': str(e),
                'port': self.port,
                'model_path': self.model_path
            }

class IviraAssistant:
    """Main assistant class that coordinates AI and search functionality"""
    
    def __init__(self, config: Dict[str, str]):
        self.config = config
        self.lm_client = LMStudioClient(config)
        self.memory = MemoryManager(config)
        self.system_prompt = "You are IVIRA, a helpful AI assistant. You have access to web search via DuckDuckGo. Be concise, accurate, and helpful. If you don't know something, say you don't know rather than making things up."
        
    def get_status(self) -> Dict[str, Any]:
        """Get full system status"""
        lm_status = self.lm_client.get_status()
        return {
            'lm_status': lm_status,
            'model_path': self.config.get('QWEN_MODEL_PATH', ''),
            'app_name': self.config.get('APP_NAME', 'IVIRA')
        }
    
    def chat(self, user_message: str) -> Dict[str, Any]:
        """
        Generate AI response
        
        Args:
            user_message: User's message
            
        Returns:
            Dictionary with response, citations, and success status
        """
        try:
            lm_status = self.lm_client.get_status()
            
            if lm_status['status'] != 'connected':
                return {
                    'success': False,
                    'error': 'LM Studio is not connected. Please ensure it is running on port 3000.',
                    'response': 'LM Studio is not connected. Please ensure it is running on port 3000.'
                }
            
            # Generate response using LM Studio API
            try:
                response_data = httpx.post(
                    f'http://{self.config["LM_STUDIO_HOST"]}:{self.config["LM_STUDIO_PORT"]}/v1/chat/completions',
                    json={
                        'model': self.lm_client.pick_model(),
                        'messages': [
                            {'role': 'system', 'content': self.system_prompt},
                            {'role': 'user', 'content': user_message}
                        ],
                        'stream': False
                    },
                    timeout=180.0  # local models can be slow, especially on first load
                )
                
                if response_data.status_code == 200:
                    data = response_data.json()
                    assistant_response = data['choices'][0]['message']['content']
                else:
                    assistant_response = f"LM Studio error: {response_data.status_code} - {response_data.text[:200]}"
            except Exception as e:
                assistant_response = f"LM Studio connection error: {str(e)[:200]}"
            
            # Save assistant response to memory
            session_id = hashlib.md5(user_message.encode()).hexdigest()[:8]
            self.memory.save_message(session_id, 'assistant', assistant_response)
            
            return {
                'success': True,
                'response': assistant_response,
                'session_id': session_id,
                'citations': []
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'response': f"Error: {str(e)}"
            }


class MemoryManager:
    """Simple memory manager for storing conversation history"""
    
    def __init__(self, config: Dict[str, str]):
        self.memory_file = os.path.join(os.path.dirname(__file__), 'memory.json')
        
    def save_message(self, session_id: str, role: str, content: str):
        """Save a message to memory"""
        try:
            if os.path.exists(self.memory_file):
                with open(self.memory_file, 'r') as f:
                    memory = json.load(f)
            else:
                memory = {'sessions': {}}
            
            if session_id not in memory['sessions']:
                memory['sessions'][session_id] = []
            
            memory['sessions'][session_id].append({
                'role': role,
                'content': content,
                'timestamp': datetime.now().isoformat()
            })
            
            with open(self.memory_file, 'w') as f:
                json.dump(memory, f, indent=2)
                
        except Exception as e:
            print(f"Memory save error: {e}")
            
    def load_messages(self, session_id: str) -> List[Dict[str, str]]:
        """Load messages for a session"""
        try:
            if os.path.exists(self.memory_file):
                with open(self.memory_file, 'r') as f:
                    memory = json.load(f)
                
                if session_id in memory['sessions']:
                    return memory['sessions'][session_id]
            return []
        except Exception as e:
            print(f"Memory load error: {e}")
            return []


if __name__ == "__main__":
    # Test the assistant
    config = {
        'LM_STUDIO_HOST': 'localhost',
        'LM_STUDIO_PORT': '3000',
        'QWEN_MODEL_PATH': '',
        'APP_NAME': 'IVIRA'
    }
    
    assistant = IviraAssistant(config)
    print("IVIRA Assistant Status:", assistant.get_status())
    
    # Test chat
    test_message = "What is artificial intelligence?"
    response = assistant.chat(test_message)
    
    print("\nUser:", test_message)
    print("Success:", response.get('success'))
    if response.get('response'):
        print("Assistant:", response['response'][:200] + '...' if len(response['response']) > 200 else response['response'])
