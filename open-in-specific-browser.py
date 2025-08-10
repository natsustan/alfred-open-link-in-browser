#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Alfred Workflow - Open URL in specified browser
Optimized version - using modular design to reduce code duplication
"""

import sys
import os
from browser_opener import BrowserOpener

def main():
    """Main function"""
    
    # Get parameters
    bundle_id = sys.argv[1] if len(sys.argv) > 1 else ''
    url = os.environ.get('current_url', '')
    browser_name = os.environ.get('browser_name', 'Browser')
    private_mode_env = os.environ.get('private_mode', '0')
    private_mode = private_mode_env == '1'
    
    # Parameter validation
    if not url:
        print("❌ Error: Failed to get current page URL")
        sys.exit(1)
    
    if not bundle_id:
        print("❌ Error: Target browser not specified")
        sys.exit(1)
    
    # Use browser opener to execute operation
    browser_opener = BrowserOpener()
    success = browser_opener.open_url_in_browser(url, bundle_id, browser_name, private_mode)
    
    if not success:
        print(f"❌ Unable to open URL in {browser_name}")
        sys.exit(1)

if __name__ == "__main__":
    main()