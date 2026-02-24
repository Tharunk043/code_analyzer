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
            path_str = str(file_path).lower()
            
            # Identify components by naming convention/class declaration
            # Using elif to prioritize more specific architectural components
            if "Activity" in name or "Fragment" in name:
                self.metadata["controllers"].append(name)
            
            elif "ViewModel" in name or "Presenter" in name:
                self.metadata["viewmodels"].append(name)

            elif "UseCase" in name or "Interactor" in name:
                self.metadata["services"].append(name) # Map UseCases to services for general structural view
            
            elif "Repository" in name or "DataSource" in name:
                self.metadata["repositories"].append(name)
            
            elif "Service" in name:
                self.metadata["services"].append(name)
            
            elif "Entity" in name or "@Entity" in content or "Model" in name or "Dto" in name:
                self.metadata["entities"].append(name)

            # Detect DI
            if any(term in content.lower() for term in ["dagger", "hilt", "koin", "@inject", "@provides", "@module"]):
                self.metadata["di_used"] = True
                if "hilt" in content.lower() and "Hilt" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("Hilt")
                if "koin" in content.lower() and "Koin" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("Koin")
                if "dagger" in content.lower() and "Hilt" not in content.lower() and "Dagger" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("Dagger")

            # Detect Auth
            auth_terms = ["auth", "login", "token", "jwt", "oauth", "firebaseauth", "credentials"]
            if any(term in content.lower() for term in auth_terms):
                self.metadata["auth_used"] = True

            # Detect DB
            if any(term in content.lower() for term in ["room", "@dao", "sqlite", "datastore", "sharedpreferences"]):
                self.metadata["db_layer"] = "Room/SQLite/DataStore"
                if "room" in content.lower() and "Room" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("Room")
                if "datastore" in content.lower() and "DataStore" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("DataStore")

            # Detect Exception Handling
            if any(term in content for term in ["CoroutineExceptionHandler", "try {", "Result.failure", "catch (e: Exception)"]):
                self.metadata["exception_layer"] = True

            # Detect Frameworks/Libraries
            lib_map = {
                "retrofit": "Retrofit",
                "compose": "Jetpack Compose",
                "navigation": "Navigation Component",
                "coroutine": "Coroutines",
                "flow": "Kotlin Flow",
                "glide": "Glide",
                "coil": "Coil",
                "workmanager": "WorkManager",
                "viewbinding": "ViewBinding",
                "databinding": "DataBinding"
            }
            for key, val in lib_map.items():
                if key in content.lower() and val not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append(val)

            # Detect Build Tools
            if "build.gradle" in name or "settings.gradle" in name:
                if "Gradle" not in self.metadata["build_tools"]:
                    self.metadata["build_tools"].append("Gradle")
            if "libs.versions.toml" in name:
                if "Version Catalog" not in self.metadata["build_tools"]:
                    self.metadata["build_tools"].append("Version Catalog")

            # Detect Testing
            if "test" in path_str:
                self.metadata["testing_info"] = "Testing files detected"
                if "junit" in content.lower() and "JUnit" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("JUnit")
                if "espresso" in content.lower() and "Espresso" not in self.metadata["frameworks"]:
                    self.metadata["frameworks"].append("Espresso")
                if "mockito" in content.lower() or "mockk" in content.lower():
                    if "Mocking" not in self.metadata["frameworks"]:
                        self.metadata["frameworks"].append("Mocking")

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
