class Comparator:
    def compare(self, report1, report2):
        """Generates a synthesized comparison report between two analyses."""
        comparison = {
            "summary": "Comparison between two versions/projects.",
            "metrics_evolution": {
                "maturity": report2["architecture_maturity_score"] - report1["architecture_maturity_score"],
                "scalability": report2["scalability_score"] - report1["scalability_score"],
                "maintainability": report2["maintainability_score"] - report1["maintainability_score"],
                "security": report2["security_score"] - report1["security_score"]
            },
            "new_strengths": [s for s in report2["strengths"] if s not in report1["strengths"]],
            "new_weaknesses": [w for w in report2["weaknesses"] if w not in report1["weaknesses"]],
            "resolved_risks": [r for r in report1["technical_risks"] if r not in report2["technical_risks"]],
            "added_capabilities": [c for c in report2["capabilities_detected"] if c not in report1["capabilities_detected"]],
            "roadmap_diff": {
                "new_immediate_actions": [a for a in report2["improvement_roadmap"]["immediate_actions"] if a not in report1["improvement_roadmap"]["immediate_actions"]]
            }
        }
        return comparison
