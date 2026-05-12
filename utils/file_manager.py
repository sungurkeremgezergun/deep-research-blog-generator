"""
File Manager
Handles file I/O operations for blog posts and research data
"""

import os
from datetime import datetime
from typing import Optional
from config.settings import Settings


class FileManager:
    """Manage file operations"""
    
    def __init__(self):
        """Initialize file manager"""
        self.output_dir = Settings.OUTPUT_DIR
        self.research_dir = Settings.RESEARCH_DIR
        
        # Create directories if they don't exist
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.research_dir, exist_ok=True)
    
    def save_blog_post(
        self,
        content: str,
        topic: str,
        metadata: Optional[dict] = None
    ) -> str:
        """
        Save blog post to file
        
        Args:
            content: Blog post content
            topic: Blog topic (used for filename)
            metadata: Optional metadata to include
            
        Returns:
            Path to saved file
        """
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = self._sanitize_filename(topic)
        filename = f"blog_{safe_topic}_{timestamp}.md"
        filepath = os.path.join(self.output_dir, filename)
        
        # Prepare content with metadata
        full_content = self._format_blog_content(content, topic, metadata)
        
        # Save file
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(full_content)
        
        print(f"💾 Blog saved: {filepath}")
        return filepath
    
    def save_research_data(
        self,
        research_data: str,
        topic: str,
        iteration: int = 0
    ) -> str:
        """
        Save research data to file
        
        Args:
            research_data: Research data content
            topic: Research topic
            iteration: Iteration number for recursive research
            
        Returns:
            Path to saved file
        """
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = self._sanitize_filename(topic)
        
        if iteration > 0:
            filename = f"research_{safe_topic}_iter{iteration}_{timestamp}.md"
        else:
            filename = f"research_{safe_topic}_{timestamp}.md"
        
        filepath = os.path.join(self.research_dir, filename)
        
        # Save file
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(research_data)
        
        print(f"💾 Research data saved: {filepath}")
        return filepath
    
    def _sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename by removing invalid characters
        
        Args:
            filename: Original filename
            
        Returns:
            Sanitized filename
        """
        # Replace Turkish characters
        replacements = {
            'ı': 'i', 'İ': 'I', 'ğ': 'g', 'Ğ': 'G',
            'ü': 'u', 'Ü': 'U', 'ş': 's', 'Ş': 'S',
            'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C'
        }
        
        for tr_char, en_char in replacements.items():
            filename = filename.replace(tr_char, en_char)
        
        # Remove invalid characters
        invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|', ' ']
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # Limit length
        return filename[:50]
    
    def _format_blog_content(
        self,
        content: str,
        topic: str,
        metadata: Optional[dict] = None
    ) -> str:
        """
        Format blog content with metadata header
        
        Args:
            content: Raw blog content
            topic: Blog topic
            metadata: Optional metadata
            
        Returns:
            Formatted content with header
        """
        header_lines = [
            "---",
            f"# {topic}",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "Tool: Deep Research Blog Generator",
        ]
        
        if metadata:
            header_lines.append("\n## Metadata")
            for key, value in metadata.items():
                header_lines.append(f"- {key}: {value}")
        
        header_lines.append("---\n")
        
        return "\n".join(header_lines) + "\n\n" + content
    
    def read_file(self, filepath: str) -> Optional[str]:
        """
        Read file content
        
        Args:
            filepath: Path to file
            
        Returns:
            File content or None if error
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            print(f"❌ Error reading file {filepath}: {e}")
            return None
    
    def list_files(self, directory: Optional[str] = None) -> list:
        """
        List files in directory
        
        Args:
            directory: Directory to list (defaults to output_dir)
            
        Returns:
            List of file paths
        """
        target_dir = directory or self.output_dir
        
        try:
            files = [
                os.path.join(target_dir, f)
                for f in os.listdir(target_dir)
                if os.path.isfile(os.path.join(target_dir, f))
            ]
            return sorted(files, key=os.path.getmtime, reverse=True)
        except Exception as e:
            print(f"❌ Error listing files: {e}")
            return []

