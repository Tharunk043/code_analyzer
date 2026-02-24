import os
import re
from pathlib import Path

class MetadataBuilder:
    def __init__(self):
        self.metadata = {
            "project_type": "Android",
            "controllers": [],
            "services": [],
            "repositories": [],
            "entities": [],
            "viewmodels": [],
            "di_used": False,
            "auth_used": False,
            "db_layer": "Not detectable",
            "exception_layer": False,
            "testing_info": "Not detectable",
            "frameworks": [],
            "build_tools": []
        }

    def analyze_files(self, file_paths):
        """Analyzes a list of files to fill the metadata dictionary."""
        for file_path in file_paths:
            content = ""
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception:
                continue

            name = file_path.name
            
            # Identify components by naming convention/class declaration
            if "Activity" in name or "Fragment" in name or "@Controller" in content:
                self.metadata["controllers"].append(name)
            if "Service" in name:
                self.metadata["services"].append(name)
            if "Repository" in name:
                self.metadata["repositories"].append(name)
            if "Entity" in name or "@Entity" in content:
                self.metadata["entities"].append(name)
            if "ViewModel" in name:
                self.metadata["viewmodels"].append(name)

            # Detect DI
            if "dagger" in content.lower() or "hilt" in content.lower() or "koin" in content.lower() or "@Inject" in content:
                self.metadata["di_used"] = True
                if "hilt" in content.lower() and "Hilt" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("Hilt")
                if "koin" in content.lower() and "Koin" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("Koin")

            # Detect Auth
            if any(term in content.lower() for term in ["auth", "login", "token", "jwt", "oauth"]):
                self.metadata["auth_used"] = True

            # Detect DB
            if "room" in content.lower() or "@Dao" in content or "sqlite" in content.lower():
                self.metadata["db_layer"] = "Room/SQLite"
                if "Room" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("Room")

            # Detect Exception Handling
            if "ExceptionHandler" in content or "@ControllerAdvice" in content or "CoroutineExceptionHandler" in content:
                self.metadata["exception_layer"] = True

            # Detect Frameworks
            if "retrofit" in content.lower():
                if "Retrofit" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("Retrofit")
            if "compose" in content.lower():
                if "Jetpack Compose" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("Jetpack Compose")

            # Detect Build Tools
            if "build.gradle" in name:
                if "Gradle" not in self.metadata["build_tools"]:
                    self.metadata["build_tools"].append("Gradle")
            if "pom.xml" in name:
                if "Maven" not in self.metadata["build_tools"]:
                    self.metadata["build_tools"].append("Maven")

            # Detect Testing
            if "test" in str(file_path).lower():
                self.metadata["testing_info"] = "Testing files detected"

        # Unique the lists
        self.metadata["controllers"] = list(set(self.metadata["controllers"]))[:20] # Limit for token budget
        self.metadata["services"] = list(set(self.metadata["services"]))[:20]
        self.metadata["repositories"] = list(set(self.metadata["repositories"]))[:20]
        self.metadata["entities"] = list(set(self.metadata["entities"]))[:20]
        self.metadata["viewmodels"] = list(set(self.metadata["viewmodels"]))[:20]

        return self.metadata

if __name__ == "__main__":
    # Test stub
    pass
