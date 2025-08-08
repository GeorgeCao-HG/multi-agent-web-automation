import asyncio
from typing import List, Dict, Any, AsyncGenerator
from datetime import datetime
import traceback

from models.workflow import WorkflowNode, WorkflowEdge, NodeType
from agents.agent_system import AgentSystem
from browser.controller import BrowserController

class WorkflowExecutor:
    """Workflow executor"""
    
    def __init__(self, agent_system: AgentSystem):
        self.agent_system = agent_system
        self.browser_controller = BrowserController()
        self.is_running = False
        self.current_execution_id = None
        
    async def execute_workflow(self, nodes: List[WorkflowNode], edges: List[WorkflowEdge]) -> AsyncGenerator[str, None]:
        """Execute workflow"""
        self.is_running = True
        self.current_execution_id = f"exec_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        try:
            yield "Building workflow graph..."
            
            # Build execution graph
            execution_graph = self.build_execution_graph(nodes, edges)
            
            yield f"Workflow graph built successfully with {len(execution_graph)} nodes"
            
            # Initialize browser if needed
            await self.initialize_browser_if_needed(nodes)
            
            # Execute workflow
            async for log_message in self.execute_graph(execution_graph, nodes):
                if not self.is_running:
                    yield "Workflow execution stopped"
                    break
                yield log_message
                
        except Exception as e:
            yield f"Workflow execution failed: {str(e)}"
            yield f"Error details: {traceback.format_exc()}"
        finally:
            self.is_running = False
            await self.cleanup()
    
    def build_execution_graph(self, nodes: List[WorkflowNode], edges: List[WorkflowEdge]) -> Dict[str, Dict]:
        """Build execution graph"""
        graph = {}
        
        # Create node mapping
        node_map = {node.id: node for node in nodes}
        
        # Build adjacency graph
        for node in nodes:
            graph[node.id] = {
                "node": node,
                "dependencies": [],  # Dependent nodes
                "dependents": [],    # Nodes that depend on this
                "executed": False,
                "result": None
            }
        
        # Add edge relationships
        for edge in edges:
            if edge.source in graph and edge.target in graph:
                graph[edge.target]["dependencies"].append(edge.source)
                graph[edge.source]["dependents"].append(edge.target)
        
        return graph
    
    async def initialize_browser_if_needed(self, nodes: List[WorkflowNode]):
        """Initialize browser if needed"""
        # Check if any task nodes require browser
        has_task_nodes = any(node.type == NodeType.TASK for node in nodes)
        
        if has_task_nodes:
            await self.browser_controller.start()
    
    async def execute_graph(self, graph: Dict[str, Dict], nodes: List[WorkflowNode]) -> AsyncGenerator[str, None]:
        """Execute graph"""
        executed_count = 0
        total_count = len(graph)
        
        # Create monitor agent
        monitor_agent = self.agent_system.create_agent(
            "monitor", "monitor", 
            type('Config', (), {'model': 'gpt-4o-mini', 'description': 'Monitor execution', 'temperature': 0.7, 'max_tokens': 2000})()
        )
        
        # Start monitoring
        await monitor_agent.execute({
            "type": "start_monitoring",
            "execution_plan": {"id": self.current_execution_id, "actions": list(graph.keys())}
        }, self.agent_system.execution_context)
        
        while executed_count < total_count and self.is_running:
            # Find nodes that can be executed (all dependencies completed)
            ready_nodes = []
            for node_id, node_info in graph.items():
                if not node_info["executed"]:
                    dependencies_met = all(
                        graph[dep]["executed"] for dep in node_info["dependencies"]
                    )
                    if dependencies_met:
                        ready_nodes.append(node_id)
            
            if not ready_nodes:
                if executed_count < total_count:
                    yield "Error: Circular dependency or deadlock detected"
                break
            
            # Execute ready nodes in parallel
            tasks = []
            for node_id in ready_nodes:
                task = self.execute_node(graph[node_id]["node"], graph)
                tasks.append((node_id, task))
            
            # Wait for all tasks to complete
            for node_id, task in tasks:
                try:
                    yield f"Executing node: {graph[node_id]['node'].data.label}"
                    
                    result = await task
                    graph[node_id]["executed"] = True
                    graph[node_id]["result"] = result
                    executed_count += 1
                    
                    yield f"Node '{graph[node_id]['node'].data.label}' execution completed"
                    
                    # Log to monitor
                    await monitor_agent.execute({
                        "type": "log_action",
                        "step": executed_count,
                        "action_result": {
                            "success": not result.get("error"),
                            "action_id": node_id,
                            "duration": 1.0
                        }
                    }, self.agent_system.execution_context)
                    
                except Exception as e:
                    yield f"Node '{graph[node_id]['node'].data.label}' execution failed: {str(e)}"
                    graph[node_id]["executed"] = True
                    graph[node_id]["result"] = {"error": str(e)}
                    executed_count += 1
                    
                    # Log error to monitor
                    await monitor_agent.execute({
                        "type": "log_action", 
                        "step": executed_count,
                        "action_result": {
                            "success": False,
                            "action_id": node_id,
                            "error": str(e)
                        }
                    }, self.agent_system.execution_context)
        
        # Generate final report
        final_report = await monitor_agent.execute({
            "type": "generate_report"
        }, self.agent_system.execution_context)
        
        yield f"Workflow execution completed, success rate: {final_report.get('summary', {}).get('success_rate', 0):.1%}"
    
    async def execute_node(self, node: WorkflowNode, graph: Dict[str, Dict]) -> Dict[str, Any]:
        """Execute single node"""
        try:
            if node.type == NodeType.AGENT:
                return await self.execute_agent_node(node, graph)
            elif node.type == NodeType.TASK:
                return await self.execute_task_node(node, graph)
            elif node.type == NodeType.MESSAGE:
                return await self.execute_message_node(node, graph)
            else:
                return {"error": f"Unknown node type: {node.type}"}
                
        except Exception as e:
            return {"error": f"Node execution failed: {str(e)}"}
    
    async def execute_agent_node(self, node: WorkflowNode, graph: Dict[str, Dict]) -> Dict[str, Any]:
        """Execute agent node"""
        agent_type = node.data.agentType
        config = node.data.config
        
        if not agent_type:
            return {"error": "Missing agent type"}
        
        # Create agent instance
        agent = self.agent_system.create_agent(node.id, agent_type, config)
        
        # Prepare input data
        input_data = await self.prepare_agent_input(node, graph)
        
        # Execute agent
        result = await agent.execute(input_data, self.agent_system.execution_context)
        
        return {"success": True, "result": result, "agent_type": agent_type}
    
    async def execute_task_node(self, node: WorkflowNode, graph: Dict[str, Dict]) -> Dict[str, Any]:
        """Execute task node"""
        url = node.data.url
        goal = node.data.goal
        task_type = node.data.taskType
        
        if not url:
            return {"error": "Missing target URL"}
        
        try:
            # Navigate to target page
            await self.browser_controller.navigate(url)
            
            # Get page HTML
            html_content = await self.browser_controller.get_page_source()
            
            # Use element selector agent to extract elements
            element_selector = self.agent_system.get_agent("element_selector")
            if not element_selector:
                element_selector = self.agent_system.create_agent(
                    "element_selector", "element_selector",
                    type('Config', (), {'model': 'gpt-4o-mini', 'description': 'Element selection', 'temperature': 0.7, 'max_tokens': 2000})()
                )
            
            elements_result = await element_selector.execute({
                "html": html_content,
                "goal": goal
            }, self.agent_system.execution_context)
            
            return {
                "success": True,
                "result": {
                    "url": url,
                    "goal": goal,
                    "task_type": task_type,
                    "elements": elements_result.get("elements", []),
                    "page_title": await self.browser_controller.get_title()
                }
            }
            
        except Exception as e:
            return {"error": f"Task execution failed: {str(e)}"}
    
    async def execute_message_node(self, node: WorkflowNode, graph: Dict[str, Dict]) -> Dict[str, Any]:
        """Execute message node"""
        message = node.data.message or "Message node"
        
        return {
            "success": True,
            "result": {
                "message": message,
                "timestamp": datetime.now().isoformat()
            }
        }
    
    async def prepare_agent_input(self, node: WorkflowNode, graph: Dict[str, Dict]) -> Dict[str, Any]:
        """Prepare input data for agent"""
        input_data = {}
        
        # Get output from dependent nodes
        for node_id, node_info in graph.items():
            if node.id in node_info.get("dependents", []) and node_info.get("executed"):
                result = node_info.get("result", {})
                if result.get("success") and "result" in result:
                    # Prepare specific input based on agent type
                    agent_type = node.data.agentType
                    
                    if agent_type == "action_selector":
                        # Action selector needs element list
                        if "elements" in result["result"]:
                            input_data["elements"] = result["result"]["elements"]
                            input_data["goal"] = result["result"].get("goal", "")
                            input_data["url"] = result["result"].get("url", "")
                    
                    elif agent_type == "action_formatter":
                        # Action formatter needs action sequence
                        if "actions" in result["result"]:
                            input_data["actions"] = result["result"]["actions"]
                            input_data["goal"] = result["result"].get("goal", "")
                            input_data["strategy"] = result["result"].get("strategy", "")
                    
                    elif agent_type == "monitor":
                        # Monitor can receive any results
                        input_data.update(result["result"])
        
        # If no input data, use default values
        if not input_data:
            input_data = {"message": f"Execute {node.data.label}"}
        
        return input_data
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            await self.browser_controller.close()
            self.agent_system.cleanup_agents()
        except Exception as e:
            print(f"Error during resource cleanup: {str(e)}")
    
    def stop(self):
        """Stop execution"""
        self.is_running = False