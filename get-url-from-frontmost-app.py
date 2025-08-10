#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Alfred Workflow - Get frontmost browser URL and generate browser selection list
Optimized version - using modular design to reduce code duplication
"""

import json
from browser_config import BrowserManager
from url_extractor import URLExtractor

def generate_alfred_items():
    """Generate Alfred Script Filter JSON output"""
    
    # Use new modular components
    url_extractor = URLExtractor()
    browser_manager = BrowserManager()
    
    # Get current URL
    current_url, current_browser = url_extractor.get_current_url()
    
    # Check URL validity
    if not current_url or not url_extractor.is_valid_url(current_url):
        return {
            "items": [{
                "title": "Unable to get current page URL",
                "subtitle": "Please ensure browser is running and has a webpage open",
                "valid": False,
                "icon": {
                    "path": "/System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/AlertStopIcon.icns"
                }
            }]
        }
    
    # Get installed browsers
    browsers = browser_manager.get_installed_browsers()
    
    if not browsers:
        return {
            "items": [{
                "title": "No installed browsers found",
                "subtitle": "Please install at least one supported browser",
                "valid": False,
                "icon": {
                    "path": "/System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/AlertStopIcon.icns"
                }
            }]
        }
    
    items = []
    
    # Display current URL info (shorten overly long URLs)
    url_display = current_url
    if len(url_display) > 60:
        url_display = url_display[:57] + "..."
    
    # Generate Alfred items for each browser
    for browser_config in browsers:
        items.append({
            "title": browser_config.name,
            "subtitle": f"Open in {browser_config.name}: {url_display}",
            "arg": browser_config.bundle_id,
            "icon": {
                "type": "fileicon",
                "path": browser_config.path
            },
            "uid": browser_config.bundle_id,
            "mods": {
                "alt": {
                    "valid": True,
                    "subtitle": f"Open in {browser_config.name} private mode: {url_display}",
                    "arg": browser_config.bundle_id,
                    "variables": {
                        "browser_name": browser_config.name,
                        "browser_bundle_id": browser_config.bundle_id,
                        "current_url": current_url,
                        "current_browser": current_browser or "Unknown",
                        "private_mode": "1"
                    }
                }
            },
            "variables": {
                "browser_name": browser_config.name,
                "browser_bundle_id": browser_config.bundle_id,
                "current_url": current_url,
                "current_browser": current_browser or "Unknown",
                "private_mode": "0"
            }
        })
    
    return {"items": items}

if __name__ == "__main__":
    result = generate_alfred_items()
    print(json.dumps(result, ensure_ascii=False, indent=2))
