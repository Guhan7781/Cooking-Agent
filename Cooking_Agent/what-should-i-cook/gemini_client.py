import json
import re
import time
from google import genai
from config import GEMINI_API_KEY, MODEL_NAME, SYSTEM_PROMPT

if GEMINI_API_KEY:
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
    except Exception as e:
        client = None
else:
    client = None

def generate_recipe_prompt(context: dict) -> str:
    prompt = f"""{SYSTEM_PROMPT}

User's available ingredients: {', '.join(context['ingredients'])}
Time limit: {context.get('max_time_minutes', 'no limit')}
Dietary restrictions: {context.get('dietary', 'none')}
Cuisine preference: {context.get('cuisine', 'any')}
Meal type: {context.get('meal_type', 'any')}

Previously rejected recipes (DO NOT SUGGEST THESE): {', '.join(context.get('rejected_recipes', []))}

You MUST return your answer EXACTLY as a JSON object matching this structure, with no markdown formatting:
{{
  "top_pick": {{
    "name": "Recipe Name",
    "emoji": "emoji",
    "time_minutes": 15,
    "difficulty": "Easy",
    "ingredients_used": ["ing1", "ing2"],
    "optional_additions": ["opt1", "opt2"],
    "steps": ["Step 1", "Step 2"],
    "why_this": "Why this recipe fits"
  }},
  "alternatives": [
    {{
      "name": "Alt 1",
      "emoji": "emoji",
      "time_minutes": 10,
      "brief": "Brief description"
    }},
    {{
      "name": "Alt 2",
      "emoji": "emoji",
      "time_minutes": 20,
      "brief": "Brief description"
    }}
  ]
}}
"""
    return prompt

def followup_question_prompt(question: str, current_recipe: dict, context: dict) -> str:
    recipe_name = current_recipe.get("top_pick", {}).get("name", "Unknown recipe")
    prompt = f"""{SYSTEM_PROMPT}

The user is currently considering making: {recipe_name}
User's ingredients: {', '.join(context['ingredients'])}
Current recipe context: {json.dumps(current_recipe)}

The user has the following question about this recipe:
"{question}"

Please provide a helpful, warm, and brief answer to their question.
"""
    return prompt

def _call_gemini_with_retry(prompt: str, max_retries: int = 3) -> str:
    if not client:
        raise ValueError("Gemini API Client not initialized.")
    backoff = 1
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            return response.text
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            time.sleep(backoff)
            backoff *= 2
    return ""

def get_recipe(context: dict) -> dict:
    prompt = generate_recipe_prompt(context)
    
    # Retry parsing JSON up to 2 times
    last_error = None
    for attempt in range(2):
        try:
            response_text = _call_gemini_with_retry(prompt)
            # Remove markdown JSON fences if present
            response_text = re.sub(r'```json\n?(.*?)\n?```', r'\1', response_text, flags=re.DOTALL)
            # Extract JSON
            match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if match:
                json_str = match.group(0)
                return json.loads(json_str)
            else:
                return json.loads(response_text)
        except json.JSONDecodeError as e:
            last_error = e
            prompt += "\n\nCRITICAL: Your previous response was NOT valid JSON. Provide ONLY valid JSON with no conversational text."
        except Exception as e:
            raise e
            
    raise ValueError(f"Failed to parse JSON after retries: {last_error}")

def ask_question(question: str, current_recipe: dict, context: dict) -> str:
    prompt = followup_question_prompt(question, current_recipe, context)
    return _call_gemini_with_retry(prompt)
