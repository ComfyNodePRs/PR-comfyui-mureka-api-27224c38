import os
import importlib
import sys
from typing import Dict, Any


def _discover_node_mappings() -> tuple[Dict[str, Any], Dict[str, str]]:
    """ Automatically discover and import all node mappings from src/nodes/ """
    node_class_mappings: Dict[str, Any] = {}
    node_display_name_mappings: Dict[str, str] = {}
    
    # Get the directory containing this __init__.py
    current_dir = os.path.dirname(__file__)
    src_dir = os.path.join(current_dir, "src")
    nodes_dir = os.path.join(current_dir, "src", "nodes")
    
    # Add src directory to Python path if it exists
    if os.path.exists(src_dir) and src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    
    if not os.path.exists(nodes_dir):
        return node_class_mappings, node_display_name_mappings
    
    # Find all Python files in src/nodes/ (excluding __init__.py)
    for filename in os.listdir(nodes_dir):
        if filename.endswith('.py') and filename != '__init__.py':
            module_name = filename[:-3]  # Remove .py extension
            
            try:
                # Try absolute import first (for ComfyUI)
                try:
                    module = importlib.import_module(f'nodes.{module_name}')
                except ImportError:
                    # Fallback to relative import (for testing)
                    module = importlib.import_module(f'.src.nodes.{module_name}', package=__name__)
                
                # Extract mappings if they exist
                if hasattr(module, 'NODE_CLASS_MAPPINGS'):
                    node_class_mappings.update(module.NODE_CLASS_MAPPINGS)
                
                if hasattr(module, 'NODE_DISPLAY_NAME_MAPPINGS'):
                    node_display_name_mappings.update(module.NODE_DISPLAY_NAME_MAPPINGS)
                    
            except Exception as import_error:
                # Log the error but continue with other modules
                print(f"Warning: Could not import {module_name}: {import_error}")
                continue
    
    return node_class_mappings, node_display_name_mappings


# Automatically discover all node mappings
NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS = _discover_node_mappings()

# Register web extension directory
WEB_DIRECTORY = "src/web"

__all__ = [
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
    "WEB_DIRECTORY",
]


