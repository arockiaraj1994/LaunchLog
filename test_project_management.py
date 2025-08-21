#!/usr/bin/env python3
"""
Test script to verify project management functionality.
"""

import sys
sys.path.append('src')

from release_manager.services.project_service import ProjectService
from release_manager.models.project import ProjectType, ProjectStatus


def test_project_management():
    """Test all project management functionality."""
    print("🧪 Testing Project Management Functionality\n")
    
    service = ProjectService()
    created_project_id = None
    
    print("1. Creating a test project...")
    try:
        import time
        unique_id = f"test-project-{int(time.time())}"
        project_data = {
            'id': unique_id,
            'name': "Test Project One",
            'description': "A test project for validation",
            'status': ProjectStatus.PLANNED,
            'type': ProjectType.WEB_APPLICATION
        }
        project = service.create_project(project_data)
        created_project_id = project.id
        print(f"   ✅ Project created: {project.name} (ID: {project.id})")
    except Exception as e:
        print(f"   ❌ Error creating project: {e}")
        import traceback
        traceback.print_exc()
        return

    print("\n2. Listing all projects...")
    try:
        projects = service.list_projects()
        print(f"   ✅ Found {len(projects)} project(s)")
        for proj in projects:
            print(f"      - {proj.name} ({proj.id}) - Status: {proj.status}")
    except Exception as e:
        print(f"   ❌ Error listing projects: {e}")
        import traceback
        traceback.print_exc()

    print("\n3. Getting project by ID...")
    try:
        if created_project_id:
            project = service.get_project(created_project_id)
            if project:
                print(f"   ✅ Retrieved project: {project.name}")
            else:
                print("   ❌ Project not found")
    except Exception as e:
        print(f"   ❌ Error getting project: {e}")
        import traceback
        traceback.print_exc()

    print("\n4. Updating project...")
    try:
        if created_project_id:
            updates = {
                'name': "Updated Test Project",
                'status': ProjectStatus.ACTIVE
            }
            updated_project = service.update_project(created_project_id, updates)
            if updated_project:
                print(f"   ✅ Project updated: {updated_project.name} - Status: {updated_project.status}")
            else:
                print("   ❌ Project update failed")
    except Exception as e:
        print(f"   ❌ Error updating project: {e}")
        import traceback
        traceback.print_exc()

    print("\n5. Searching projects...")
    try:
        results = service.search_projects("Updated")
        print(f"   ✅ Search found {len(results)} project(s)")
        for proj in results:
            print(f"      - {proj.name}")
    except Exception as e:
        print(f"   ❌ Error searching projects: {e}")
        import traceback
        traceback.print_exc()

    print("\n6. Getting project statistics...")
    try:
        stats = service.get_project_statistics()
        print(f"   ✅ Statistics retrieved successfully")
        print(f"      Total projects: {stats.get('total_projects', 0)}")
        print(f"      Active projects: {stats.get('active_projects', 0)}")
    except Exception as e:
        print(f"   ❌ Error getting statistics: {e}")
        import traceback
        traceback.print_exc()

    print("\n7. Deleting test project...")
    try:
        if created_project_id:
            success = service.delete_project(created_project_id)
            if success:
                print("   ✅ Project deleted successfully")
            else:
                print("   ❌ Project deletion failed")
    except Exception as e:
        print(f"   ❌ Error deleting project: {e}")
        import traceback
        traceback.print_exc()

    print("\n🎉 Project management test completed!")


if __name__ == "__main__":
    test_project_management()
