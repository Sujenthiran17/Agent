import subprocess
import time
import os
import sys
import webbrowser
import threading

def run_backend():
    print("Starting Backend...")
    os.chdir("backend")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    subprocess.run(["uvicorn", "main:app", "--port", "8000"])

def run_frontend():
    print("Starting Frontend...")
    os.chdir("frontend")
    # Check if node_modules exists, if not install
    if not os.path.exists("node_modules"):
        print("Installing frontend dependencies (this may take a minute)...")
        subprocess.run(["npm", "install"], shell=True)
    subprocess.run(["npm", "run", "dev"], shell=True)

def main():
    root_dir = os.getcwd()
    
    # Start backend in a thread
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # Wait for backend to initialize
    time.sleep(5)
    
    # Start frontend in a thread
    os.chdir(root_dir)
    frontend_thread = threading.Thread(target=run_frontend, daemon=True)
    frontend_thread.start()
    
    # Wait for frontend to start
    time.sleep(5)
    
    # Open browser
    print("\nStudyForge is ready!")
    print("Backend: http://localhost:8000")
    print("Frontend: http://localhost:5173")
    webbrowser.open("http://localhost:5173")
    
    # Keep main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping servers...")

if __name__ == "__main__":
    main()
