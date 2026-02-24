import json
from openai import OpenAI
import os

class Analyzer:
    def __init__(self, api_key, base_url=None):
        self.base_url = base_url or "https://api.groq.com/openai/v1" if api_key.startswith("gsk_") else base_url
        self.client = OpenAI(api_key=api_key, base_url=self.base_url)

    def analyze(self, metadata, model=None):
        """Sends metadata to OpenAI/Groq and returns the structured JSON report."""
        if not model:
            model = "llama-3.3-70b-versatile" if self.base_url and "groq" in self.base_url else "gpt-4o"
        
        prompt = f"""
You are a senior Android software architect and technical auditor.
Analyze the following Kotlin-based Android project based strictly on the provided metadata.

PROJECT METADATA:
Project Type: {metadata.get('project_type')}
Activities/Fragments (Controllers): {metadata.get('controllers')}
UseCases/Interactors/Services: {metadata.get('services')}
Repositories/DataSources: {metadata.get('repositories')}
Entities/Models/DTOs: {metadata.get('entities')}
ViewModels/Presenters: {metadata.get('viewmodels')}
Dependency Injection (Hilt/Koin/Dagger): {metadata.get('di_used')}
Authentication (Firebase/JWT/OAuth): {metadata.get('auth_used')}
Persistence Layer: {metadata.get('db_layer')}
Exception/Error Handling: {metadata.get('exception_layer')}
Testing Strategy: {metadata.get('testing_info')}
Frameworks/Libraries Detected: {metadata.get('frameworks')}
Build Configuration: {metadata.get('build_tools')}

REQUIRED OUTPUT FORMAT (STRICT JSON):
{{
  "architecture_pattern_detected": "e.g., MVVM, MVI, Clean Architecture",
  "architecture_maturity_score": 0,
  "scalability_score": 0,
  "maintainability_score": 0,
  "security_score": 0,
  "strengths": [],
  "weaknesses": [],
  "missing_layers": [],
  "technical_risks": [],
  "capabilities_detected": [],
  "anti_patterns_detected": [],
  "improvement_roadmap": {{
    "immediate_actions": [],
    "short_term_improvements": [],
    "long_term_architecture_upgrades": []
  }},
  "overall_assessment": "Provide a detailed summary of the Android professional quality."
}}

Be critical and objective from an Android Best Practices perspective (Google's Recommended Architecture). Avoid fluff.
"""
        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a professional software auditor."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )

        return json.loads(response.choices[0].message.content)
