#!/usr/bin/env python3
"""Main entry point for LinkedIn Content Automation"""
import sys
import logging
import argparse
from pathlib import Path

import urllib3

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from utils import setup_logging
from orchestrator import LiveLinkInOrchestrator

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='LinkedIn Content Automation - Post AI news automatically'
    )
    parser.add_argument(
        '--mode',
        choices=['once', 'schedule', 'interactive', 'test'],
        default='interactive',
        help='Running mode'
    )
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(level=getattr(logging, args.log_level))
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 50)
    logger.info("LinkedIn Content Orchestrator Started")
    logger.info("=" * 50)
    
    try:
        orchestrator = LiveLinkInOrchestrator()
        
        if args.mode == 'once':
            orchestrator.run_once()
        elif args.mode == 'schedule':
            orchestrator.schedule_posting()
        elif args.mode == 'test':
            orchestrator._test_configuration()
        else:  # interactive
            orchestrator.run_interactive()
    
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
