# What Should I Cook? 🍳

An AI-powered kitchen assistant terminal application, powered by Google's Gemini LLM.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Get your Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

3. Copy the `.env.example` file to `.env` and configure your API key:
   ```bash
   cp .env.example .env
   # Edit .env and set GEMINI_API_KEY
   ```

4. Run the application:
   ```bash
   python main.py
   ```

## Features
- Full conversational interface via terminal
- Powered by `gemini-2.0-flash`
- Proactive agentic re-planning loop
- Kitchen countdown timers
- Recipe saving and shopping list generation
- Follow-up Q&A for recipes
