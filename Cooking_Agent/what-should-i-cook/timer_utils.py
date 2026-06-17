import threading
import time
from display import Colors

def timer_worker(total_seconds: int):
    intervals = 4
    for i in range(1, intervals):
        time.sleep(total_seconds / intervals)
        perc = int((i / intervals) * 100)
        print(f"\n{Colors.YELLOW}⏱️ Timer Update: {perc}% done!{Colors.RESET}")
    time.sleep(total_seconds / intervals)
    print(f"\n{Colors.GREEN}⏰ DING! Your food should be ready!{Colors.RESET}")

def start_timer(minutes: float):
    seconds = int(minutes * 60)
    t = threading.Thread(target=timer_worker, args=(seconds,), daemon=True)
    t.start()
    print(f"{Colors.YELLOW}⏱️ Started a {minutes}-minute kitchen timer in the background.{Colors.RESET}")
    return t
