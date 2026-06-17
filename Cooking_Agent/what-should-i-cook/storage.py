import json
import os
from display import Colors

def save_favorite(recipe: dict):
    filepath = "favorites.json"
    favorites = []
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                favorites = json.load(f)
        except Exception:
            pass # ignore parse errors for simplicity
            
    favorites.append(recipe)
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(favorites, f, indent=2)
        
    print(f"{Colors.GREEN}📌 Recipe saved to {filepath}! You now have {len(favorites)} favorite(s).{Colors.RESET}")

def append_shopping_list(items: list[str]):
    filepath = "shopping_list.txt"
    with open(filepath, "a", encoding="utf-8") as f:
        for item in items:
            f.write(f"- [ ] {item}\n")
    print(f"{Colors.GREEN}🛒 Added to {filepath}!{Colors.RESET}")
