import google.generativeai as genai
import json
import re
from flask import Flask, render_template, request, jsonify

# Configure your Gemini API key
genai.configure(api_key="GEMINI_API_KEY")  # <-- Replace with your real API key

model = genai.GenerativeModel("models/gemini-2.5-flash")
app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/roadmap")
def roadmap_page():
    return render_template("roadmap.html")

@app.route("/generate", methods=["POST"])
def generate():
    data = request.get_json()
    topic = data.get("topic", "")
    
    # Prompt sent to Gemini
    prompt = f"""
    You are a helpful AI that generates learning roadmaps in JSON format.

For the topic "{topic}", create a roadmap divided into Beginner, Intermediate, and Advanced levels.

Each level should contain 3–5 steps. Each step must include:
- "description": a short actionable learning step
- "resources": a list of 1–2 online resource links with title and url

Return ONLY valid JSON in this format:
[
  {{
    "level": "Beginner",
    "steps": [
      {{
        "description": "...",
        "resources": [{{"title": "...", "url": "https://..."}}]
      }}
    ]
  }},
  {{
    "level": "Intermediate",
    "steps": [ ... ]
  }},
  {{
    "level": "Advanced",
    "steps": [ ... ]
  }}
]
"""

    try:
        # ✅ Step 2: Use Gemini's generateContent API
        response = model.generate_content(prompt)

        content = response.text.strip()

        # ✅ Step 3: Optional cleanup if Gemini wraps response in code block
        if content.startswith("```json"):
            content = content.replace("```json", "").replace("```", "").strip()

        # ✅ Step 2: Use json.loads() to parse
        roadmap = json.loads(content)

        return jsonify(roadmap)

    except Exception as e:
        return jsonify({"error": f"❌ {str(e)}"})
    
@app.route("/career", methods=["POST"])
def career():
    data = request.get_json()
    topic = data.get("topic", "")

    prompt = f"""
You are a career advisor AI.

Based on the topic "{topic}", suggest 4–5 relevant career paths or job roles someone can pursue after learning it.
Also include useful certifications or industries they may target.

Return ONLY valid JSON like this:
{{
  "suggestions": [
    "Data Scientist – with Python and SQL skills.",
    "Automation Engineer – using Python and scripting.",
    "Get certified: Google Data Analytics, IBM Data Science.",
    "Work in industries: healthcare, finance, marketing."
  ]
}}
"""

    try:
        model = genai.GenerativeModel("models/gemini-2.5-flash")
        response = model.generate_content(prompt)

        # Raw text
        content = response.text.strip()

        # Clean any code block markers
        content = content.replace("```json", "").replace("```", "").strip()

        # Try to parse JSON strictly
        try:
            parsed = json.loads(content)
        except Exception:
            # If parsing fails, fall back: wrap raw text inside suggestions
            parsed = {"suggestions": [content]}

        #print("DEBUG CAREER RESPONSE:", parsed)  # log in terminal

        # Normalize output to always have "suggestions"
        if isinstance(parsed, dict) and "suggestions" in parsed:
            return jsonify(parsed)
        elif isinstance(parsed, list):
            return jsonify({"suggestions": parsed})
        else:
            return jsonify({"suggestions": [str(parsed)]})

    except Exception as e:
        return jsonify({"error": str(e)})


if __name__ == "__main__":
    app.run(debug=True)