from typing import Dict, Any, Optional
import os
import re
from pathlib import Path
from agents.base_agent import BaseAgent
import aiofiles

class FileAgent(BaseAgent):
    """
    File Agent handles safe file operations within user's Documents directory.
    Provides read, write, list, and basic file management capabilities.
    """
    
    def __init__(self):
        super().__init__("file")
        self.file_keywords = [
            'file', 'read', 'write', 'save', 'open', 'create',
            'list', 'show files', 'directory', 'folder'
        ]
        # Restrict operations to Documents directory for security
        self.allowed_base_path = Path.home() / "Documents"
        self.allowed_base_path.mkdir(exist_ok=True)
        
        # Allowed file extensions for safety
        self.allowed_extensions = {
            '.txt', '.md', '.json', '.csv', '.log', '.py', '.js', 
            '.html', '.css', '.xml', '.yaml', '.yml'
        }
        
        self.max_file_size = 10 * 1024 * 1024  # 10MB limit
    
    def can_handle(self, user_input: str) -> bool:
        """Check if input contains file-related keywords"""
        user_lower = user_input.lower()
        return any(keyword in user_lower for keyword in self.file_keywords)
    
    async def handle(self, user_input: str, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Handle file operation requests.
        
        Args:
            user_input: The user's file operation request
            context: Recent conversation history (optional)
            
        Returns:
            Dict with operation results and metadata
        """
        try:
            user_lower = user_input.lower()
            
            # Determine operation type
            if any(word in user_lower for word in ['read', 'open', 'show content']):
                return await self._handle_read_file(user_input)
            elif any(word in user_lower for word in ['write', 'save', 'create']):
                return await self._handle_write_file(user_input)
            elif any(word in user_lower for word in ['list', 'show files', 'directory']):
                return await self._handle_list_files(user_input)
            else:
                return {
                    "response": """I can help with file operations! Here's what I can do:
                    
• **Read files**: "read my notes.txt" or "show content of file.md"
• **Write files**: "save this to notes.txt: Hello world!" 
• **List files**: "list files" or "show files in Documents"

All operations are safely restricted to your Documents folder.""",
                    "agent": self.name,
                    "success": True,
                    "metadata": {"operation": "help"}
                }
            
        except Exception as e:
            self.logger.error(f"Error in file agent: {e}")
            return {
                "response": "I encountered an error while handling your file request. Please try again.",
                "agent": self.name,
                "success": False,
                "error": str(e)
            }
    
    async def _handle_read_file(self, user_input: str) -> Dict[str, Any]:
        """Handle file reading requests"""
        filename = self._extract_filename(user_input)
        
        if not filename:
            return {
                "response": "Please specify which file you'd like me to read. For example: 'read my notes.txt'",
                "agent": self.name,
                "success": False
            }
        
        file_path = self._get_safe_path(filename)
        if not file_path:
            return {
                "response": f"Cannot access file '{filename}'. Files must be in your Documents folder and have allowed extensions.",
                "agent": self.name,
                "success": False
            }
        
        if not file_path.exists():
            return {
                "response": f"File '{filename}' not found in your Documents folder.",
                "agent": self.name,
                "success": False
            }
        
        if file_path.stat().st_size > self.max_file_size:
            return {
                "response": f"File '{filename}' is too large to read (max 10MB).",
                "agent": self.name,
                "success": False
            }
        
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                content = await f.read()
            
            return {
                "response": f"**Contents of {filename}:**\n\n```\n{content}\n```",
                "agent": self.name,
                "success": True,
                "metadata": {
                    "operation": "read",
                    "filename": filename,
                    "file_size": len(content)
                }
            }
            
        except UnicodeDecodeError:
            return {
                "response": f"Cannot read '{filename}' - it appears to be a binary file or uses unsupported encoding.",
                "agent": self.name,
                "success": False
            }
    
    async def _handle_write_file(self, user_input: str) -> Dict[str, Any]:
        """Handle file writing requests"""
        # Try to extract filename and content from user input
        write_match = re.search(r'(?:save|write|create)(?:\s+this)?(?:\s+to)?\s+([^\s:]+):\s*(.*)', user_input, re.IGNORECASE | re.DOTALL)
        
        if not write_match:
            return {
                "response": """To save content to a file, please use this format:
'save to filename.txt: Your content here'

For example: 'save to notes.txt: This is my note content'""",
                "agent": self.name,
                "success": False
            }
        
        filename = write_match.group(1).strip()
        content = write_match.group(2).strip()
        
        if not content:
            return {
                "response": "Please provide content to save. Format: 'save to filename.txt: Your content here'",
                "agent": self.name,
                "success": False
            }
        
        file_path = self._get_safe_path(filename)
        if not file_path:
            return {
                "response": f"Cannot save to '{filename}'. Files must be in your Documents folder and have allowed extensions.",
                "agent": self.name,
                "success": False
            }
        
        try:
            async with aiofiles.open(file_path, 'w', encoding='utf-8') as f:
                await f.write(content)
            
            return {
                "response": f"Successfully saved content to '{filename}' in your Documents folder.",
                "agent": self.name,
                "success": True,
                "metadata": {
                    "operation": "write",
                    "filename": filename,
                    "content_length": len(content)
                }
            }
            
        except Exception as e:
            return {
                "response": f"Failed to save file '{filename}': {str(e)}",
                "agent": self.name,
                "success": False
            }
    
    async def _handle_list_files(self, user_input: str) -> Dict[str, Any]:
        """Handle file listing requests"""
        try:
            files = []
            for file_path in self.allowed_base_path.iterdir():
                if file_path.is_file() and file_path.suffix in self.allowed_extensions:
                    size = file_path.stat().st_size
                    size_str = self._format_file_size(size)
                    files.append(f"• {file_path.name} ({size_str})")
            
            if not files:
                response = "Your Documents folder is empty (or contains no supported file types)."
            else:
                response = f"**Files in your Documents folder:**\n\n" + "\n".join(files)
            
            return {
                "response": response,
                "agent": self.name,
                "success": True,
                "metadata": {
                    "operation": "list",
                    "file_count": len(files),
                    "directory": str(self.allowed_base_path)
                }
            }
            
        except Exception as e:
            return {
                "response": f"Failed to list files: {str(e)}",
                "agent": self.name,
                "success": False
            }
    
    def _extract_filename(self, user_input: str) -> Optional[str]:
        """Extract filename from user input"""
        # Look for common patterns
        patterns = [
            r'(?:read|open|show)\s+(?:my\s+)?([^\s]+)',
            r'(?:read|open|show)\s+(?:the\s+)?(?:file\s+)?([^\s]+)',
            r'([^\s]+\.(?:txt|md|json|csv|log|py|js|html|css|xml|yaml|yml))',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, user_input, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _get_safe_path(self, filename: str) -> Optional[Path]:
        """Get safe file path within allowed directory"""
        try:
            # Remove any directory traversal attempts
            clean_filename = os.path.basename(filename)
            file_path = self.allowed_base_path / clean_filename
            
            # Check if file extension is allowed
            if file_path.suffix.lower() not in self.allowed_extensions:
                return None
            
            # Ensure path is within allowed directory
            if not str(file_path.resolve()).startswith(str(self.allowed_base_path.resolve())):
                return None
            
            return file_path
            
        except Exception:
            return None
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"