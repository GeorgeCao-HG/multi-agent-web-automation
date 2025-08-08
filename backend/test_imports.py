#!/usr/bin/env python3
"""
Test script to verify all imports work correctly
"""

try:
    print("Testing imports...")
    
    # Test models
    from models.workflow import AgentConfig, WorkflowNode
    print("✅ models.workflow imported successfully")
    
    # Test agents
    from agents.base_agent import BaseAgent
    print("✅ agents.base_agent imported successfully")
    
    from agents.agent_system import AgentSystem
    print("✅ agents.agent_system imported successfully")
    
    # Test workflow
    from workflow.executor import WorkflowExecutor
    print("✅ workflow.executor imported successfully")
    
    # Test browser
    from browser.controller import BrowserController
    print("✅ browser.controller imported successfully")
    
    print("\n🎉 All imports successful! The backend should now work.")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("There are still import issues to fix.")
except Exception as e:
    print(f"❌ Other error: {e}")