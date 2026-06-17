def parse_ingredients(input_str: str) -> list[str]:
    # Handle comma-separated, "and"-separated, or space-separated
    input_str = input_str.replace(" and ", ",").lower().strip()
    if "," in input_str:
        items = [i.strip() for i in input_str.split(",")]
    else:
        items = [i.strip() for i in input_str.split()]
    
    normalized = []
    filler_words = ["some ", "a few ", "a bit of ", "leftover ", "fresh ", "some", "a", "an"]
    
    for item in items:
        if not item: continue
        
        # Remove filler words at the start
        has_filler = True
        while has_filler:
            has_filler = False
            for word in filler_words:
                if item.startswith(word):
                    item = item[len(word):].strip()
                    has_filler = True
                    break
        
        # basic singularization
        if item.endswith("oes"):
            item = item[:-2]
        elif item.endswith("s") and not item.endswith("ss"):
            item = item[:-1]
            
        # aliases (basic)
        if "cheddar" in item: item = "cheese"
        if "bell pepper" in item: item = "pepper"
        
        if item:
            normalized.append(item)
        
    return normalized

def extract_preference(input_str: str) -> str:
    return input_str.strip().lower()
