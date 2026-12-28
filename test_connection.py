"""
Test IVIRA AI Assistant Connection
Tests LM Studio connection and API endpoints
"""
import asyncio
import httpx
import aiohttp
from duckduckgo_search import AsyncDDGS
from duckduckgo_search.exceptions import DuckDuckGoSearchException

async def test_lm_studio(host: str = "localhost", port: int = 3000):
    """Test connection to LM Studio server"""
    print("Testing LM Studio on %s:%d..." % (host, port))
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get("http://%s:%d/v1/models" % (host, port))
            
            if response.status_code == 200:
                models = response.json()
                print("SUCCESS: LM Studio connection!")
                print("   Available models:")
                if isinstance(models, list):
                    for model in models:
                        print("   - %s" % model)
                elif isinstance(models, dict) and 'data' in models:
                    for model in models['data']:
                        print("   - %s" % model.get('id', 'unknown'))
                else:
                    print("   %s" % models)
                return True
            else:
                print("FAILED: LM Studio connection %s" % response.status_code)
                print("   Response: %s" % response.text[:200])
                return False
        except Exception as e:
            print("FAILED: LM Studio connection error: %s" % e)
            return False

async def test_web_search(query: str = "test"):
    """Test DuckDuckGo web search"""
    print("\nTesting web search for: %s..." % query)
    
    try:
        ddgs = AsyncDDGS()
        await ddgs.__aenter__()
        results = ddgs.text(query)
        results_list = []
        try:
            async for result in results:
                results_list.append(result)
        except DuckDuckGoSearchException as e:
            await ddgs.__aexit__(None, None, None)
            print("FAILED: Web search rate limited: %s" % e)
            return False
        except Exception as e:
            await ddgs.__aexit__(None, None, None)
            print("FAILED: Web search error: %s" % e)
            return False
        
        if results_list:
            print("SUCCESS: Web search!")
            print("   Found %d results:" % len(results_list))
            for result in results_list[:5]:
                print("   - %s" % result['body'][:100])
            return True
        else:
            await ddgs.__aexit__(None, None, None)
            print("FAILED: Web search returned no results")
            return False
    except Exception as e:
        await ddgs.__aexit__(None, None, None)
        print("FAILED: Web search error: %s" % e)
        return False

async def test_http_client():
    """Test HTTP client functionality"""
    print("\nTesting HTTP client...")
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get("https://httpbin.org/get", timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    print("SUCCESS: HTTP client working!")
                    return True
                else:
                    print("FAILED: HTTP client returned status: %s" % response.status)
                    return False
    except Exception as e:
        print("FAILED: HTTP client error: %s" % e)
        return False

async def run_tests():
    """Run all tests"""
    print("=" * 50)
    print("IVIRA AI Assistant - Connection Tests")
    print("=" * 50)
    
    lm_ok = await test_lm_studio()
    search_ok = await test_web_search("test")
    http_ok = await test_http_client()
    
    print("\n" + "=" * 50)
    print("Test Summary:")
    print("=" * 50)
    print("LM Studio: %s" % ("PASS" if lm_ok else "FAIL"))
    print("Web Search: %s" % ("PASS" if search_ok else "FAIL"))
    print("HTTP Client: %s" % ("PASS" if http_ok else "FAIL"))
    
    all_pass = lm_ok and search_ok and http_ok
    print("\nOverall: %s" % ("All tests passed!" if all_pass else "Some tests failed"))
    
    return all_pass

if __name__ == "__main__":
    result = asyncio.run(run_tests())
    exit(0 if result else 1)
