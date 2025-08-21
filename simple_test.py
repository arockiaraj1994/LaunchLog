"""
Simple test to check project service.
"""

import sys
sys.path.append('src')

from release_manager.services.project_service import ProjectService
from release_manager.models.project import ProjectType, ProjectStatus

print("🧪 Simple Project Service Test")

# Initialize service
service = ProjectService()
print("✅ Service initialized")

# Test creating a project
import time
unique_id = f"test-{int(time.time())}"
project_data = {
    'id': unique_id,
    'name': 'Simple Test Project',
    'description': 'A simple test',
    'status': ProjectStatus.PLANNED,
    'type': ProjectType.WEB_APPLICATION
}

try:
    project = service.create_project(project_data)
    print(f"✅ Project created: {project.name}")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("🎉 Test completed!")
