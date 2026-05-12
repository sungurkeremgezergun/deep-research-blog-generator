#!/usr/bin/env python3
"""
Deep Research Blog Generator - Main Orchestration
Modular architecture with recursive research capability
"""

import sys
import argparse
from typing import Optional

# Import all modules
from config.settings import Settings
from core.translator import Translator
from core.researcher import RecursiveResearcher
from core.generator import ContentGenerator
from utils.logger import Logger
from utils.file_manager import FileManager


class BlogGeneratorOrchestrator:
    """Main orchestrator for the blog generation pipeline"""
    
    def __init__(self, verbose: bool = True):
        """
        Initialize orchestrator
        
        Args:
            verbose: Enable verbose logging
        """
        self.logger = Logger(verbose=verbose)
        self.translator = Translator(logger=self.logger)
        self.researcher = RecursiveResearcher(logger=self.logger)
        self.generator = ContentGenerator(logger=self.logger)
        self.file_manager = FileManager()
    
    def generate_blog(
        self,
        topic_tr: str,
        save_output: bool = True
    ) -> Optional[str]:
        """
        Main pipeline: TR topic → Research → Generate blog
        
        Args:
            topic_tr: Turkish blog topic
            save_output: Save blog to file
            
        Returns:
            Generated blog post or None if error
        """
        try:
            # Header
            self.logger.section("🚀 DEEP RESEARCH BLOG GENERATOR")
            self.logger.info(f"Topic: {topic_tr}")
            self.logger.divider()
            
            # Step 1: Translation
            self.logger.section("STEP 1: TRANSLATION")
            topic_en = self.translator.translate_topic(topic_tr)
            
            if not topic_en:
                self.logger.error("Translation failed")
                return None
            
            self.logger.divider()
            
            # Step 2: Recursive Research
            self.logger.section("STEP 2: RECURSIVE RESEARCH")
            research_context = self.researcher.conduct_recursive_research(
                topic=topic_en,
                topic_tr=topic_tr
            )
            
            if not research_context or len(research_context) < 100:
                self.logger.error("Research produced insufficient data")
                return None
            
            # Show research stats
            stats = self.researcher.get_research_stats()
            self.logger.info(f"Research Statistics:")
            self.logger.info(f"  • Total searches: {stats['total_searches']}")
            self.logger.info(f"  • Total iterations: {stats['total_iterations']}")
            self.logger.info(f"  • Unique sources: {stats['total_sources']}")
            
            self.logger.divider()
            
            # Step 3: Content Generation
            self.logger.section("STEP 3: CONTENT GENERATION")
            blog_post = self.generator.generate_blog_post(
                topic_tr=topic_tr,
                research_context=research_context
            )
            
            if not blog_post:
                self.logger.error("Content generation failed")
                return None
            
            # Validate
            self.generator.validate_blog_post(blog_post)
            
            self.logger.divider()
            
            # Step 4: Save Output
            if save_output:
                self.logger.section("STEP 4: SAVING OUTPUT")
                
                metadata = {
                    "research_searches": stats['total_searches'],
                    "research_iterations": stats['total_iterations'],
                    "unique_sources": stats['total_sources'],
                    "word_count": len(blog_post.split())
                }
                
                filepath = self.file_manager.save_blog_post(
                    content=blog_post,
                    topic=topic_tr,
                    metadata=metadata
                )
                
                self.logger.success(f"Blog saved to: {filepath}")
            
            # Final success
            self.logger.divider()
            self.logger.section("✅ GENERATION COMPLETE!")
            self.logger.info(f"Total word count: ~{len(blog_post.split())} words")
            
            return blog_post
            
        except KeyboardInterrupt:
            self.logger.warning("\n\nProcess interrupted by user")
            return None
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            import traceback
            traceback.print_exc()
            return None


def main():
    """Main entry point"""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="Deep Research Blog Generator with Recursive Research",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py "Yapay Zeka Nedir?"
  python main.py "Çölyak Hastalığı Nedir?" --verbose
  python main.py "Blockchain Teknolojisi" --no-save
  
For interactive mode:
  python main.py
        """
    )
    
    parser.add_argument(
        "topic",
        nargs="?",
        help="Blog topic in Turkish (optional, will prompt if not provided)"
    )
    
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Don't save output to file (print to console only)"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=True,
        help="Enable verbose logging (default: True)"
    )
    
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Disable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Validate settings
    try:
        Settings.validate()
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("\nPlease check your .env file and ensure all required API keys are set:")
        print("  - OPENROUTER_API_KEY")
        sys.exit(1)
    
    # Get topic
    topic_tr = args.topic
    
    if not topic_tr:
        print("\n🚀 Deep Research Blog Generator")
        print("=" * 60)
        topic_tr = input("\n📝 Enter blog topic (Turkish): ").strip()
    
    if not topic_tr:
        print("❌ No topic provided")
        sys.exit(1)
    
    # Set verbosity
    verbose = args.verbose and not args.quiet
    
    # Create orchestrator
    orchestrator = BlogGeneratorOrchestrator(verbose=verbose)
    
    # Generate blog
    result = orchestrator.generate_blog(
        topic_tr=topic_tr,
        save_output=not args.no_save
    )
    
    # Exit with appropriate code
    if result:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()

