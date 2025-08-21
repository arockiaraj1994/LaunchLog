#!/usr/bin/env python3
"""
Comprehensive test comparing file-based and database-based project services.
"""

import sys
sys.path.append('src')

from release_manager.services.service_factory import ProjectServiceFactory
from release_manager.models.project import ProjectType, ProjectStatus


def test_service_comparison():
    """Test and compare both file-based and database services."""
    print("🔄 Testing Service Comparison\n")
    
    # Create both services
    file_service = ProjectServiceFactory.create_file_service()
    db_service = ProjectServiceFactory.create_database_service(testing=True)
    
    # Clean up test data
    db_service.cleanup_test_data()
    
    # Test data
    import time
    test_projects = [
        {
            'id': f'compare-web-{int(time.time())}',
            'name': 'Web Application Project',
            'description': 'A web application for testing',
            'status': ProjectStatus.ACTIVE,
            'type': ProjectType.WEB_APPLICATION,
            'owner': 'web_team',
            'current_version': '1.0.0'
        },
        {
            'id': f'compare-api-{int(time.time())}',
            'name': 'API Project',
            'description': 'An API service for testing',
            'status': ProjectStatus.PLANNED,
            'type': ProjectType.API,
            'owner': 'api_team',
            'current_version': '0.1.0'
        }
    ]
    
    print("1. Testing project creation...")
    
    # Test file service
    print("   📁 File Service:")
    file_projects = []
    for proj_data in test_projects:
        try:
            project = file_service.create_project(proj_data)
            file_projects.append(project)
            print(f"      ✅ Created: {project.name}")
        except Exception as e:
            print(f"      ❌ Error: {e}")
    
    # Test database service
    print("   🗄️  Database Service:")
    db_projects = []
    for proj_data in test_projects:
        try:
            project = db_service.create_project(proj_data)
            db_projects.append(project)
            print(f"      ✅ Created: {project.name}")
        except Exception as e:
            print(f"      ❌ Error: {e}")
    
    print("\n2. Testing project listing...")
    
    # Test file service listing
    file_list = file_service.list_projects()
    print(f"   📁 File Service: {len(file_list)} projects")
    
    # Test database service listing
    db_list = db_service.list_projects()
    print(f"   🗄️  Database Service: {len(db_list)} projects")
    
    print("\n3. Testing search functionality...")
    
    # Test file service search
    file_search = file_service.search_projects("web")
    print(f"   📁 File Service search 'web': {len(file_search)} results")
    
    # Test database service search
    db_search = db_service.search_projects("web")
    print(f"   🗄️  Database Service search 'web': {len(db_search)} results")
    
    print("\n4. Testing statistics...")
    
    # Test file service statistics
    try:
        file_stats = file_service.get_project_statistics()
        print(f"   📁 File Service stats: {file_stats['total_projects']} total")
    except Exception as e:
        print(f"   📁 File Service stats error: {e}")
    
    # Test database service statistics
    try:
        db_stats = db_service.get_project_statistics()
        print(f"   🗄️  Database Service stats: {db_stats['total_projects']} total")
    except Exception as e:
        print(f"   🗄️  Database Service stats error: {e}")
    
    print("\n5. Testing updates...")
    
    if file_projects:
        try:
            updated = file_service.update_project(
                file_projects[0].id,
                {'name': 'Updated Web App (File)', 'current_version': '1.1.0'}
            )
            print(f"   📁 File Service update: {updated.name if updated else 'Failed'}")
        except Exception as e:
            print(f"   📁 File Service update error: {e}")
    
    if db_projects:
        try:
            updated = db_service.update_project(
                db_projects[0].id,
                {'name': 'Updated Web App (DB)', 'current_version': '1.1.0'}
            )
            print(f"   🗄️  Database Service update: {updated.name if updated else 'Failed'}")
        except Exception as e:
            print(f"   🗄️  Database Service update error: {e}")
    
    print("\n6. Performance comparison...")
    
    import time
    
    # Time file service operations
    start_time = time.time()
    for i in range(10):
        file_service.list_projects()
    file_time = time.time() - start_time
    print(f"   📁 File Service (10 list operations): {file_time:.4f}s")
    
    # Time database service operations
    start_time = time.time()
    for i in range(10):
        db_service.list_projects()
    db_time = time.time() - start_time
    print(f"   🗄️  Database Service (10 list operations): {db_time:.4f}s")
    
    print("\n7. Testing service factory...")
    
    # Test auto service selection
    auto_service = ProjectServiceFactory.create_service(testing=True)
    service_type = type(auto_service).__name__
    print(f"   🏭 Auto-selected service: {service_type}")
    
    # Test explicit database service
    explicit_db = ProjectServiceFactory.create_database_service(testing=True)
    print(f"   🏭 Explicit database service: {type(explicit_db).__name__}")
    
    # Test explicit file service
    explicit_file = ProjectServiceFactory.create_file_service()
    print(f"   🏭 Explicit file service: {type(explicit_file).__name__}")
    
    print("\n8. Cleanup...")
    
    # Clean up database test data
    db_service.cleanup_test_data()
    print("   🗄️  Database test data cleaned")
    
    # Note: File service cleanup would require manual deletion
    print("   📁 File service data remains (manual cleanup required)")
    
    print("\n🎉 Service comparison test completed!")
    print("\n📊 Summary:")
    print(f"   - File Service: Simple, fast for small datasets, human-readable storage")
    print(f"   - Database Service: Scalable, ACID compliance, advanced querying")
    print(f"   - Both services implement the same interface for easy switching")


if __name__ == "__main__":
    test_service_comparison()
