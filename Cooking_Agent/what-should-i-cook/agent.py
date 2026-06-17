import sys
from display import Colors, print_banner, print_recipe, ThinkingAnimation
from input_parser import parse_ingredients, extract_preference
from gemini_client import get_recipe, ask_question
from storage import save_favorite, append_shopping_list
from timer_utils import start_timer
from config import GEMINI_API_KEY

class CookingAgent:
    def __init__(self):
        self.context = {
            "ingredients": [],
            "max_time_minutes": "",
            "dietary": "",
            "cuisine": "",
            "meal_type": "",
            "rejected_recipes": [],
            "conversation_history": []
        }
        self.current_recipe = None
        self.active_timers = []
        
    def _prompt(self, msg: str) -> str:
        try:
            if msg:
                print(f"{Colors.CYAN}{msg}{Colors.RESET}")
            return input("> ").strip()
        except KeyboardInterrupt:
            self._exit_gracefully()
        except EOFError:
            self._exit_gracefully()
            
    def _exit_gracefully(self):
        print(f"\n{Colors.GREEN}👋 Enjoy your meal! Happy cooking! 🎉🍳{Colors.RESET}")
        sys.exit(0)

    def run(self):
        print_banner()
        if not GEMINI_API_KEY:
            print(f"{Colors.RED}ERROR: GEMINI_API_KEY is not set.{Colors.RESET}")
            print(f"{Colors.YELLOW}Please get an API key from https://aistudio.google.com/apikey{Colors.RESET}")
            print(f"{Colors.YELLOW}and save it in a .env file as GEMINI_API_KEY=your_key_here{Colors.RESET}")
            return

        print(f"👋 Hey there! Hungry? Let me help you figure out what to cook!\n")
        
        self._gather_info()
        self._plan_loop()
        
    def _gather_info(self):
        while True:
            ings_input = self._prompt("🥕 What ingredients do you have? (comma-separated):")
            if ings_input:
                self.context["ingredients"] = parse_ingredients(ings_input)
                break
            print(f"{Colors.YELLOW}Please enter at least one ingredient!{Colors.RESET}")
            
        self.context["max_time_minutes"] = extract_preference(self._prompt("⏱️  Time limit? (e.g., \"20 min\" or Enter for no limit):"))
        self.context["dietary"] = extract_preference(self._prompt("🥗 Dietary restrictions? (e.g., vegetarian, gluten-free, or Enter for none):"))
        self.context["cuisine"] = extract_preference(self._prompt("🌍 Cuisine preference? (Enter for any):"))
        self.context["meal_type"] = extract_preference(self._prompt("🍽️  Meal type? (breakfast/lunch/dinner/snack, Enter for any):"))

    def _plan_loop(self):
        rejection_count = 0
        while True:
            anim = ThinkingAnimation()
            anim.start()
            try:
                self.context["replanning"] = False
                recipe = get_recipe(self.context)
                self.current_recipe = recipe
                anim.stop()
                print_recipe(recipe)
                if not self._followup_menu():
                    break # User exited
            except Exception as e:
                anim.stop()
                print(f"{Colors.RED}Oops! Something went wrong communicating with Chef AI: {e}{Colors.RESET}")
                choice = self._prompt("Want to try again? (y/n)")
                if choice.lower() != 'y':
                    break
                    
            if self.context.get("replanning"):
                rejection_count += 1
                if rejection_count >= 5:
                    print(f"{Colors.YELLOW}I'm running low on ideas with these ingredients.{Colors.RESET}")
                    choice = self._prompt("Want to add more items? (y/n)")
                    if choice.lower() == 'y':
                        new_ings = self._prompt("🥕 New ingredients (comma-separated):")
                        self.context["ingredients"].extend(parse_ingredients(new_ings))
                        self.context["rejected_recipes"].clear()
                        rejection_count = 0
                            
    def _followup_menu(self) -> bool:
        while True:
            print(f"\nWhat would you like to do?")
            recipe_time = self.current_recipe.get("top_pick", {}).get("time_minutes", 10)
            print(f"[1] ⏱️  Start a kitchen countdown timer for {recipe_time} minutes")
            print(f"[2] 📌 Save this recipe to your favorites")
            print(f"[3] 🛒 Generate a shopping list for optional add-ins")
            print(f"[4] 💬 Ask Chef AI a question about this recipe")
            print(f"[5] 🔄 Show me a different recipe instead")
            print(f"[6] ❌ I'm done, thanks!")
            
            alts = self.current_recipe.get("alternatives", [])
            alt_option_start = 7
            for i, alt in enumerate(alts, start=alt_option_start):
                alt_name = alt.get("name", "Alternative")
                print(f"[{i}] 🍳 Proceed with suggestion: {alt_name}")
            
            choice = self._prompt("")
            
            if choice == '1':
                t = start_timer(float(recipe_time))
                self.active_timers.append(t)
            elif choice == '2':
                save_favorite(self.current_recipe["top_pick"])
            elif choice == '3':
                addins = self.current_recipe.get("top_pick", {}).get("optional_additions", [])
                if addins:
                    append_shopping_list(addins)
                else:
                    print(f"{Colors.YELLOW}No optional add-ins for this recipe!{Colors.RESET}")
            elif choice == '4':
                q = self._prompt("💬 What's your question?")
                anim = ThinkingAnimation()
                anim.start()
                try:
                    ans = ask_question(q, self.current_recipe, self.context)
                    anim.stop()
                    print(f"\n💡 {Colors.CYAN}{ans}{Colors.RESET}")
                except Exception as e:
                    anim.stop()
                    print(f"{Colors.RED}Failed to ask Chef AI: {e}{Colors.RESET}")
            elif choice == '5':
                name = self.current_recipe.get("top_pick", {}).get("name", "Unknown")
                self.context["rejected_recipes"].append(name)
                print(f"\n🔄 No problem! Let me think of something else...")
                self.context["replanning"] = True
                return True # Return true to continue the plan loop
            elif choice == '6':
                self._exit_gracefully()
                return False
            else:
                try:
                    choice_idx = int(choice)
                    if alt_option_start <= choice_idx < alt_option_start + len(alts):
                        alt = alts[choice_idx - alt_option_start]
                        alt_name = alt.get("name", "Alternative")
                        print(f"\n{Colors.GREEN}🍳 You've decided to proceed with {alt_name}!{Colors.RESET}")
                        print(f"\n{Colors.GREEN}👋 Welcome to your new meal! Enjoy your cooking! 🎉🍳{Colors.RESET}")
                        sys.exit(0)
                except ValueError:
                    pass
                print(f"{Colors.RED}Invalid choice. Please pick a valid number.{Colors.RESET}")
