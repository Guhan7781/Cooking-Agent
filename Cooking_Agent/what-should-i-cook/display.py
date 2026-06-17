import sys
import threading
import time

class Colors:
    GREEN = '\033[92m'
    CYAN = '\033[96m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    MAGENTA = '\033[95m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

def print_banner():
    banner = f"""
{Colors.CYAN}╔═══════════════════════════════════════════════════╗
║         🍳 WHAT SHOULD I COOK? 🍳                 ║
║         Your AI-Powered Kitchen Assistant         ║
║         Powered by Google Gemini ✨               ║
╚═══════════════════════════════════════════════════╝{Colors.RESET}
"""
    print(banner)

def print_recipe(recipe: dict):
    if "top_pick" not in recipe:
        print(f"{Colors.RED}Invalid recipe format received.{Colors.RESET}")
        return
        
    r = recipe["top_pick"]
    alts = recipe.get("alternatives", [])
    
    name = r.get("name", "Unknown Recipe").upper()
    emoji = r.get("emoji", "🍽️")
    time_min = r.get("time_minutes", "?")
    diff = r.get("difficulty", "?")
    steps = r.get("steps", [])
    why = r.get("why_this", "")
    opt = r.get("optional_additions", [])
    
    print(f"\n{Colors.GREEN}╔══════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.GREEN}║  {emoji}  {Colors.BOLD}{name.ljust(50)}{Colors.RESET}{Colors.GREEN}║{Colors.RESET}")
    print(f"{Colors.GREEN}║  ⏱️  {str(time_min)} minutes | Difficulty: {diff.ljust(29)}║{Colors.RESET}")
    print(f"{Colors.GREEN}╠══════════════════════════════════════════════════════════════╣{Colors.RESET}")
    print(f"{Colors.GREEN}║{Colors.RESET}                                                              {Colors.GREEN}║{Colors.RESET}")
    print(f"{Colors.GREEN}║{Colors.RESET}  Steps:                                                      {Colors.GREEN}║{Colors.RESET}")
    
    for i, step in enumerate(steps, 1):
        step_text = f"  {i}. {step}"
        # text wrapping logic simplified for fixed width display
        while len(step_text) > 0:
            print(f"{Colors.GREEN}║{Colors.RESET} {str(step_text)[:60].ljust(61)}{Colors.GREEN}║{Colors.RESET}")
            step_text = step_text[60:]
            if step_text:
                step_text = "     " + step_text

    print(f"{Colors.GREEN}║{Colors.RESET}                                                              {Colors.GREEN}║{Colors.RESET}")
    
    why_text = f"  💡 Why this? {why}"
    while len(why_text) > 0:
        print(f"{Colors.GREEN}║{Colors.RESET} {str(why_text)[:60].ljust(61)}{Colors.GREEN}║{Colors.RESET}")
        why_text = why_text[60:]
        if why_text:
            why_text = "     " + why_text

    print(f"{Colors.GREEN}║{Colors.RESET}                                                              {Colors.GREEN}║{Colors.RESET}")
    
    if opt:
        opt_str = f"  🌶️  Optional add-ins: {', '.join(opt)}"
        while len(opt_str) > 0:
            print(f"{Colors.GREEN}║{Colors.RESET} {str(opt_str)[:60].ljust(61)}{Colors.GREEN}║{Colors.RESET}")
            opt_str = opt_str[60:]
            if opt_str:
                opt_str = "     " + opt_str
                
    print(f"{Colors.GREEN}╠══════════════════════════════════════════════════════════════╣{Colors.RESET}")
    print(f"{Colors.GREEN}║{Colors.RESET}  Also consider:                                              {Colors.GREEN}║{Colors.RESET}")
    for a in alts:
        alt_name = a.get("name", "")
        alt_emoji = a.get("emoji", "")
        alt_time = a.get("time_minutes", "")
        alt_str = f"  • {alt_emoji} {alt_name} ({alt_time} min)"
        print(f"{Colors.GREEN}║{Colors.RESET} {str(alt_str)[:60].ljust(61)}{Colors.GREEN}║{Colors.RESET}")
    print(f"{Colors.GREEN}╚══════════════════════════════════════════════════════════════╝{Colors.RESET}")


class ThinkingAnimation:
    def __init__(self, message="🤔 Chef AI is thinking"):
        self.message = message
        self.running = False
        self.thread = None

    def _animate(self):
        dots = 0
        while self.running:
            sys.stdout.write(f"\r{Colors.MAGENTA}{self.message}{'.' * dots}{' ' * (3 - dots)}{Colors.RESET}")
            sys.stdout.flush()
            time.sleep(0.5)
            dots = (dots + 1) % 4
            
    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._animate)
        self.thread.start()
        
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
        sys.stdout.write("\r" + " " * 60 + "\r") # clear line
        sys.stdout.flush()
