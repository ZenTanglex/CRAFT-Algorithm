"""
Interactive Guide for CRAFT Algorithm Implementation
"""
import sys
import platform
import os
 
def print_colored(text, color="blue"):
    """Print colored text to console"""
    colors = {
        "blue": "\033[94m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "red": "\033[91m",
        "bold": "\033[1m",
        "underline": "\033[4m",
        "end": "\033[0m"
    }
    
    print(f"{colors.get(color, '')}{text}{colors['end']}")
 
def detect_platform():
    """Detect the operating system and provide appropriate commands"""
    system = platform.system()
    if system == "Darwin":  # macOS
        return {
            "python": "python3",
            "pip": "python3 -m pip",
            "is_macos": True
        }
    else:  # Windows, Linux, etc.
        return {
            "python": "python",
            "pip": "pip",
            "is_macos": False
        }
 
def check_virtual_env():
    """Check if running in a virtual environment"""
    return hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
 
def show_guide():
    """Display the guide for using the CRAFT algorithm implementation"""
    platform_info = detect_platform()
    in_venv = check_virtual_env()
    
    print_colored("\n===== CRAFT Algorithm Implementation Guide =====", "bold")
    
    # Show virtual environment status
    if in_venv:
        print_colored("✓ Virtual environment is active", "green")
    else:
        if platform_info["is_macos"]:
            print_colored("⚠ Not running in a virtual environment", "yellow")
            print_colored("It's recommended to use a virtual environment on macOS to avoid system conflicts.", "yellow")
            print("\nTo create and activate a virtual environment:")
            print("  1. python3 -m venv venv")
            print("  2. source venv/bin/activate")
            print("  3. python3 -m pip install -r requirements.txt")
            print("  4. Run this guide again")
            
            proceed = input("\nDo you want to proceed anyway? (y/n): ").lower()
            if proceed != 'y':
                print_colored("\nPlease set up a virtual environment and try again.", "green")
                return
    
    print_colored("\nWhat is CRAFT?", "yellow")
    print("CRAFT (Computerized Relative Allocation of Facilities Technique) is an algorithm")
    print("used for facility layout planning. It helps optimize the arrangement of departments")
    print("in a facility to minimize material flow costs between departments.")
    
    print_colored("\nHow to use this implementation:", "yellow")
    print("1. Run the main application:")
    print_colored(f"   {platform_info['python']} craft_algorithm.py", "green")
    print("   This will guide you through entering your own data interactively.\n")
    
    print("2. Run the example with predefined data:")
    print_colored(f"   {platform_info['python']} craft_example.py", "green")
    print("   This will run with example data for demonstration purposes.\n")
    
    print_colored("Input Requirements:", "yellow")
    print("- Total Area: Define the width and height of your facility")
    print("- Departments: Define the name and area of each department")
    print("- Flow Matrix: Material flow between departments (randomly generated from 1-10)")
    
    print_colored("\nOutput:", "yellow")
    print("- Visual layout of the optimized department arrangement")
    print("- Material flow paths between departments")
    print("- The optimized layout will be saved as 'craft_layout.png'")
    
    print_colored("\nTips for better results:", "yellow")
    print("- Ensure the total department area is less than or equal to the total facility area")
    print("- Use meaningful department names for better visualization")
    print("- For large numbers of departments, consider running multiple times to compare results")
    
    print_colored("\nReady to start?", "bold")
    choice = input("Would you like to run the [F]ull application, the [E]xample, or [Q]uit? ").lower()
    
    python_cmd = platform_info['python']
    
    if choice == 'f':
        print("\nStarting the full CRAFT algorithm implementation...")
        print("(Make sure you have matplotlib and numpy installed)")
        
        try:
            if platform_info["is_macos"]:
                os.system(f"{python_cmd} craft_algorithm.py")
            else:
                import craft_algorithm
                craft = craft_algorithm.CRAFTAlgorithm()
                craft.run()
        except ImportError as e:
            print_colored(f"\nError: {e}", "red")
            print("\nPlease make sure you have installed the required dependencies:")
            if platform_info["is_macos"]:
                print_colored("  python3 -m pip install -r requirements.txt", "green")
            else:
                print_colored("  pip install -r requirements.txt", "green")
            
    elif choice == 'e':
        print("\nStarting the example with predefined data...")
        print("(Make sure you have matplotlib and numpy installed)")
        
        try:
            if platform_info["is_macos"]:
                os.system(f"{python_cmd} craft_example.py")
            else:
                import craft_example
                # The example will run automatically through the import
        except ImportError as e:
            print_colored(f"\nError: {e}", "red")
            print("\nPlease make sure you have installed the required dependencies:")
            if platform_info["is_macos"]:
                print_colored("  python3 -m pip install -r requirements.txt", "green")
            else:
                print_colored("  pip install -r requirements.txt", "green")
    else:
        print_colored("\nThanks for checking out the CRAFT algorithm implementation!", "green")
        print(f"Run '{python_cmd} guide.py' anytime to see this guide again.")
 
if __name__ == "__main__":
    try:
        show_guide()
    except KeyboardInterrupt:
        print_colored("\n\nExiting the guide. Have a nice day!", "yellow")
    except Exception as e:
        print_colored(f"\nAn error occurred: {e}", "red")
        print("Make sure you have all the required dependencies installed.")
        
        platform_info = detect_platform()
        if platform_info["is_macos"]:
            print("For macOS users:")
            print_colored("  1. python3 -m venv venv", "green")
            print_colored("  2. source venv/bin/activate", "green")
            print_colored("  3. python3 -m pip install -r requirements.txt", "green")
        else:
            print_colored("  pip install -r requirements.txt", "green") 