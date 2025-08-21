#!/usr/bin/env python3
"""
Test script to verify database-backed project management functionality.
"""

import sys
sys.path.append('src')

from release_manager.services.database_service import DatabaseProjectService
from release_manager.models.project import ProjectType, ProjectStatus


def test_database_project_management():
    """Test all database project management functionality."""
    print("🧪 Testing Database Project Management Functionality\n")
    
    # Use test database
    service = DatabaseProjectService(testing=True)
    created_project_id = None
    
    # Clean up any existing test data
    service.cleanup_test_data()
    
    print("1. Creating a test project...")
    try:
        import time
        unique_id = f"db-test-project-{int(time.time())}"
        project_data = {
            'id': unique_id,
            'name': "Database Test Project One",
            'description': "A test project for database validation",
            'status': ProjectStatus.PLANNED,
            'type': ProjectType.WEB_APPLICATION,
            'owner': 'test_user',
            'tags': ['test', 'database'],
            'category': 'testing'
        }
        project = service.create_project(project_data)
        created_project_id = project.id
        print(f"   ✅ Project created: {project.name} (ID: {project.id})")
        print(f"      Owner: {project.owner}")
        print(f"      Tags: {project.tags}")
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
                print(f"      Type: {project.type}")
                print(f"      Status: {project.status}")
                print(f"      Created: {project.created_at}")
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
                'name': "Updated Database Test Project",
                'status': ProjectStatus.ACTIVE,
                'current_version': '1.0.0',
                'category': 'production'
            }
            updated_project = service.update_project(created_project_id, updates)
            if updated_project:
                print(f"   ✅ Project updated: {updated_project.name}")
                print(f"      Status: {updated_project.status}")
                print(f"      Version: {updated_project.current_version}")
                print(f"      Category: {updated_project.category}")
            else:
                print("   ❌ Project update failed")
    except Exception as e:
        print(f"   ❌ Error updating project: {e}")
        import traceback
        traceback.print_exc()

    print("\n5. Searching projects...")
    try:
        results = service.search_projects("Database")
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
        print(f"      By status: {stats.get('by_status', {})}")
        print(f"      By type: {stats.get('by_type', {})}")
    except Exception as e:
        print(f"   ❌ Error getting statistics: {e}")
        import traceback
        traceback.print_exc()

    print("\n7. Testing filters...")
    try:
        # Test filter by status
        active_projects = service.get_projects_by_status(ProjectStatus.ACTIVE)
        print(f"   ✅ Found {len(active_projects)} active project(s)")
        
        # Test filter by type
        web_projects = service.get_projects_by_type(ProjectType.WEB_APPLICATION)
        print(f"   ✅ Found {len(web_projects)} web application project(s)")
    except Exception as e:
        print(f"   ❌ Error testing filters: {e}")
        import traceback
        traceback.print_exc()

    print("\n8. Creating additional test projects...")
    try:
        # Create a few more projects for better testing
        additional_projects = [
            {
                'id': f"db-test-api-{int(time.time())}",
                'name': "API Test Project",
                'description': "Testing API project type",
                'status': ProjectStatus.ACTIVE,
                'type': ProjectType.API,
                'owner': 'api_team'
            },
            {
                'id': f"db-test-mobile-{int(time.time())}",
                'name': "Mobile Test Project",
                'description': "Testing mobile project",
                'status': ProjectStatus.PLANNED,
                'type': ProjectType.MOBILE_APP,
                'owner': 'mobile_team'
            }
        ]
        
        for proj_data in additional_projects:
            project = service.create_project(proj_data)
            print(f"   ✅ Created: {project.name} ({project.type})")
    except Exception as e:
        print(f"   ❌ Error creating additional projects: {e}")
        import traceback
        traceback.print_exc()

    print("\n9. Final statistics check...")
    try:
        stats = service.get_project_statistics()
        print(f"   ✅ Final statistics:")
        print(f"      Total projects: {stats.get('total_projects', 0)}")
        print(f"      Active projects: {stats.get('active_projects', 0)}")
        print(f"      By status: {stats.get('by_status', {})}")
        print(f"      By type: {stats.get('by_type', {})}")
        print(f"      Recent activity: {len(stats.get('recent_activity', []))} recent updates")
    except Exception as e:
        print(f"   ❌ Error getting final statistics: {e}")
        import traceback
        traceback.print_exc()

    print("\n10. Cleaning up test data...")
    try:
        service.cleanup_test_data()
        print("   ✅ Test data cleaned up successfully")
    except Exception as e:
        print(f"   ❌ Error cleaning up: {e}")
        import traceback
        traceback.print_exc()

    print("\n🎉 Database project management test completed!")


if __name__ == "__main__":
    test_database_project_management()
