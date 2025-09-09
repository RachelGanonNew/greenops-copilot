"""
Environment setup script for GreenOps Copilot.

This script helps set up the development environment with all necessary
dependencies and configurations.
"""
import os
import sys
import subprocess
import platform
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Project directories
BASE_DIR = Path(__file__).parent.parent
BACKEND_DIR = BASE_DIR / "backend"
FRONTEND_DIR = BASE_DIR / "frontend"
ENV_FILE = BACKEND_DIR / ".env"
ENV_EXAMPLE_FILE = BACKEND_DIR / ".env.example"

# Platform-specific commands
IS_WINDOWS = platform.system() == "Windows"
PYTHON = "python" if not IS_WINDOWS else "python"
PIP = "pip" if not IS_WINDOWS else "pip"

class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_header(text: str) -> None:
    """Print a formatted header."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.upper()}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}")

def print_success(text: str) -> None:
    """Print a success message."""
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")

def print_warning(text: str) -> None:
    """Print a warning message."""
    print(f"{Colors.WARNING}⚠️  {text}{Colors.ENDC}")

def print_error(text: str) -> None:
    """Print an error message."""
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}", file=sys.stderr)

def run_command(
    cmd: str, 
    cwd: Optional[Path] = None, 
    check: bool = True,
    capture_output: bool = False
) -> Tuple[bool, str]:
    """
    Run a shell command and return (success, output).
    
    Args:
        cmd: The command to run
        cwd: Working directory for the command
        check: If True, raise an exception on non-zero exit code
        capture_output: If True, capture and return command output
        
    Returns:
        Tuple of (success, output)
    """
    if cwd:
        print(f"Running in {cwd}: {cmd}")
    else:
        print(f"Running: {cmd}")
    
    try:
        result = subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            shell=True,
            check=check,
            capture_output=capture_output,
            text=True
        )
        output = result.stdout if capture_output else ""
        return True, output
    except subprocess.CalledProcessError as e:
        if capture_output:
            error_msg = e.stderr if e.stderr else str(e)
        else:
            error_msg = str(e)
        return False, error_msg

def check_python_version() -> bool:
    """Check if Python version is supported."""
    print_header("Checking Python Version")
    
    try:
        import sys
        version = sys.version_info
        version_str = f"{version.major}.{version.minor}.{version.micro}"
        
        if version >= (3, 8):
            print_success(f"Python {version_str} is supported")
            return True
        else:
            print_error(f"Python {version_str} is not supported. Please use Python 3.8 or higher.")
            return False
    except Exception as e:
        print_error(f"Error checking Python version: {e}")
        return False

def setup_virtualenv() -> bool:
    """Set up a Python virtual environment."""
    print_header("Setting Up Python Virtual Environment")
    
    venv_dir = BACKEND_DIR / ".venv"
    
    # Check if virtual environment already exists
    if venv_dir.exists():
        print_success(f"Virtual environment already exists at {venv_dir}")
        return True
    
    # Create virtual environment
    success, output = run_command(
        f"{PYTHON} -m venv {venv_dir}",
        cwd=BACKEND_DIR
    )
    
    if success:
        print_success("Virtual environment created successfully")
        return True
    else:
        print_error(f"Failed to create virtual environment: {output}")
        return False

def install_dependencies() -> bool:
    """Install Python dependencies."""
    print_header("Installing Python Dependencies")
    
    # Upgrade pip first
    pip_upgrade_cmd = f"{PIP} install --upgrade pip"
    if not IS_WINDOWS:
        pip_upgrade_cmd = f"source .venv/bin/activate && {pip_upgrade_cmd}"
    
    success, _ = run_command(pip_upgrade_cmd, cwd=BACKEND_DIR)
    if not success:
        print_warning("Failed to upgrade pip, but continuing...")
    
    # Install dependencies
    requirements_files = ["requirements.txt"]
    
    for req_file in requirements_files:
        req_path = BACKEND_DIR / req_file
        if not req_path.exists():
            print_warning(f"Requirements file not found: {req_path}")
            continue
            
        install_cmd = f"{PIP} install -r {req_path}"
        if not IS_WINDOWS:
            install_cmd = f"source .venv/bin/activate && {install_cmd}"
        
        success, output = run_command(install_cmd, cwd=BACKEND_DIR)
        if success:
            print_success(f"Installed dependencies from {req_file}")
        else:
            print_error(f"Failed to install dependencies from {req_file}: {output}")
            return False
    
    return True

def setup_database() -> bool:
    """Set up the database."""
    print_header("Setting Up Database")
    
    # Check if .env file exists
    if not ENV_FILE.exists() and ENV_EXAMPLE_FILE.exists():
        print_warning(".env file not found. Creating from .env.example...")
        import shutil
        shutil.copy(ENV_EXAMPLE_FILE, ENV_FILE)
        print_success("Created .env file from .env.example")
    
    # Initialize the database
    python_cmd = "python" if IS_WINDOWS else "source .venv/bin/activate && python"
    
    # Run migrations
    success, output = run_command(
        f"{python_cmd} -m scripts.db_migrate upgrade",
        cwd=BACKEND_DIR
    )
    
    if success:
        print_success("Database migrations applied successfully")
    else:
        print_error(f"Failed to apply database migrations: {output}")
        return False
    
    return True

def setup_frontend() -> bool:
    """Set up the frontend dependencies."""
    print_header("Setting Up Frontend")
    
    if not FRONTEND_DIR.exists():
        print_warning("Frontend directory not found. Skipping frontend setup.")
        return True
    
    # Install Node.js dependencies
    if not (FRONTEND_DIR / "node_modules").exists():
        print("Installing Node.js dependencies...")
        success, output = run_command("npm install", cwd=FRONTEND_DIR)
        
        if success:
            print_success("Node.js dependencies installed successfully")
        else:
            print_error(f"Failed to install Node.js dependencies: {output}")
            return False
    else:
        print_success("Node.js dependencies already installed")
    
    return True

def generate_env_file() -> bool:
    """Generate a .env file if it doesn't exist."""
    if ENV_FILE.exists():
        print_success(".env file already exists")
        return True
    
    if not ENV_EXAMPLE_FILE.exists():
        print_error("Neither .env nor .env.example found")
        return False
    
    try:
        with open(ENV_EXAMPLE_FILE, 'r') as src, open(ENV_FILE, 'w') as dst:
            dst.write("# Generated by setup script\n")
            for line in src:
                if line.strip() and not line.startswith('#'):
                    key = line.split('=')[0]
                    dst.write(f"{key}=\n")  # Empty value for user to fill in
                else:
                    dst.write(line)
        
        print_success(f"Created {ENV_FILE} from {ENV_EXAMPLE_FILE}")
        print_warning("Please edit the .env file with your configuration")
        return True
    except Exception as e:
        print_error(f"Failed to create .env file: {e}")
        return False

def print_success_banner() -> None:
    """Print a success banner with next steps."""
    print_header("Setup Complete!")
    print(f"{Colors.OKGREEN}✅ Your GreenOps Copilot environment is ready!{Colors.ENDC}\n")
    
    print(f"{Colors.BOLD}Next steps:{Colors.ENDC}")
    print("1. Edit the .env file with your configuration")
    print("2. Start the backend server:")
    print(f"   {Colors.OKCYAN}cd {BACKEND_DIR}")
    print(f"   {Colors.OKCYAN}{'source .venv/bin/activate && ' if not IS_WINDOWS else ''}uvicorn app.main:app --reload{Colors.ENDC}")
    print("3. In a new terminal, start the frontend:")
    print(f"   {Colors.OKCYAN}cd {FRONTEND_DIR}")
    print(f"   {Colors.OKCYAN}npm run dev{Colors.ENDC}")
    print("\nVisit http://localhost:3000 in your browser to access the application.")

def main() -> int:
    """Main entry point for the setup script."""
    print(f"{Colors.HEADER}{Colors.BOLD}")
    print("  ⚡ GreenOps Copilot - Development Environment Setup")
    print("  " + "=" * 50)
    print(f"{Colors.ENDC}")
    
    # Check if running in the correct directory
    if not (BACKEND_DIR.exists() and BACKEND_DIR.is_dir()):
        print_error("Please run this script from the project root directory")
        return 1
    
    # Run setup steps
    steps = [
        ("Checking Python version", check_python_version),
        ("Setting up virtual environment", setup_virtualenv),
        ("Installing dependencies", install_dependencies),
        ("Generating environment file", generate_env_file),
        ("Setting up database", setup_database),
        ("Setting up frontend", setup_frontend),
    ]
    
    all_success = True
    for step_name, step_func in steps:
        print(f"\n{Colors.BOLD}Step: {step_name}{Colors.ENDC}")
        success = step_func()
        if not success:
            print_error(f"Failed to complete step: {step_name}")
            all_success = False
            break
    
    if all_success:
        print_success_banner()
        return 0
    else:
        print_error("\nSetup failed. Please check the error messages above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
