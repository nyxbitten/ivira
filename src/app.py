"""
Ivira - Main Application Entry Point
"""
import sys
import os

# Add src to path
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SRC_DIR)

def start_server():
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, app_dir=SRC_DIR)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Start Ivira AI Assistant")
    parser.add_argument("--web", action="store_true", help="Start the web UI")
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode")
    parser.add_argument("--server", action="store_true", help="Start API server only")
    
    args = parser.parse_args()
    
    # Check if Python version is compatible
    import sys as py_sys
    if py_sys.version_info.major < 3 or py_sys.version_info.major > 3:
        print("Error: Python 3.12.x is required")
        return 1
    
    print("=" * 60)
    print("🚀 Ivira AI Assistant")
    print("=" * 60)
    
    if args.web:
        print("\n🌐 Starting Web Interface...")
        import threading, webbrowser
        # open the browser shortly after the server starts
        threading.Timer(3, webbrowser.open, ['http://localhost:8000']).start()
        start_server()
    
    elif args.cli:
        print("\n🖥️  Running in CLI mode...")
        from cli import main as start_cli
        start_cli()
    
    elif args.server:
        print("\n📡 Starting API Server...")
        start_server()
    
    else:
        print("\nUsage:")
        print("  python src/app.py --web     # Start web interface")
        print("  python src/app.py --cli     # Run in CLI mode")
        print("  python src/app.py --server  # Start API server only")
        print()
        print("Or run: python src/main.py")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())