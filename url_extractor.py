#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
URL Extractor Tool Module
Unified handling for extracting URLs from various browsers
"""

import subprocess
import time
import re
from typing import Optional, Tuple
from browser_config import BrowserManager, BrowserConfig


class URLExtractor:
    """URL Extractor"""
    
    def __init__(self, timeout: int = 3):
        self.timeout = timeout
        self.browser_manager = BrowserManager()
    
    def get_frontmost_app(self) -> Optional[str]:
        """Get current frontmost application"""
        try:
            result = subprocess.run([
                'osascript', '-e', 
                'tell application "System Events" to return name of first application process whose frontmost is true'
            ], capture_output=True, text=True, timeout=self.timeout)
            
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
        return None
    
    def is_browser_running(self, app_name: str) -> bool:
        """Check if browser is running"""
        try:
            result = subprocess.run([
                'osascript', '-e', 
                f'tell application "System Events" to (name of processes) contains "{app_name}"'
            ], capture_output=True, text=True, timeout=2)
            
            return result.returncode == 0 and result.stdout.strip() == "true"
        except Exception:
            return False
    
    def get_url_from_browser_applescript(self, config: BrowserConfig) -> Optional[str]:
        """Get URL from browser using AppleScript (suitable for most browsers)"""
        try:
            script = f'''
            tell application "{config.applescript_name}"
                if (count of windows) > 0 then
                    try
                        set currentURL to URL of {'current tab' if config.name == 'Safari' else 'active tab'} of window 1
                        if currentURL is not missing value and currentURL is not "" then
                            return currentURL
                        end if
                    end try
                end if
            end tell
            return ""
            '''
            
            result = subprocess.run(['osascript', '-e', script], 
                                  capture_output=True, text=True, timeout=self.timeout)
            
            if result.returncode == 0 and result.stdout.strip():
                url = result.stdout.strip()
                if url and url != "":
                    return url
        except Exception:
            pass
        return None
    
    def get_url_from_firefox_keyboard(self) -> Optional[str]:
        """Get URL from Firefox (using keyboard shortcut method)"""
        try:
            # Save clipboard
            save_result = subprocess.run(['pbpaste'], capture_output=True, text=True)
            original_clipboard = save_result.stdout if save_result.returncode == 0 else ""
            
            # Copy URL
            script = '''
            tell application "System Events"
                keystroke "l" using command down
                delay 0.1
                keystroke "c" using command down
                delay 0.1
            end tell
            '''
            
            result = subprocess.run(['osascript', '-e', script], 
                                  capture_output=True, text=True, timeout=self.timeout)
            
            if result.returncode == 0:
                time.sleep(0.2)
                url_result = subprocess.run(['pbpaste'], capture_output=True, text=True)
                
                if url_result.returncode == 0:
                    url = url_result.stdout.strip()
                    
                    # Restore clipboard
                    if original_clipboard:
                        subprocess.run(['pbcopy'], input=original_clipboard, text=True)
                    
                    if url and (url.startswith(('http://', 'https://')) or 'localhost' in url):
                        return url
            
            # Restore clipboard
            if original_clipboard:
                subprocess.run(['pbcopy'], input=original_clipboard, text=True)
                
        except Exception:
            pass
        return None
    
    def get_url_from_browser(self, config: BrowserConfig) -> Optional[str]:
        """Get URL from specified browser"""
        # Firefox requires special handling
        if config.name == "Firefox":
            return self.get_url_from_firefox_keyboard()
        else:
            return self.get_url_from_browser_applescript(config)
    
    def get_current_url(self) -> Tuple[Optional[str], Optional[str]]:
        """Get current browser URL - intelligent detection method"""
        
        frontmost_app = self.get_frontmost_app()
        
        # Get all installed browsers
        installed_browsers = self.browser_manager.get_installed_browsers()
        
        # First try current frontmost browser
        if frontmost_app:
            for config in installed_browsers:
                if (config.name.lower() in frontmost_app.lower() and 
                    self.is_browser_running(config.applescript_name)):
                    url = self.get_url_from_browser(config)
                    if url:
                        return url, config.name
        
        # Then try all running browsers
        for config in installed_browsers:
            if self.is_browser_running(config.applescript_name):
                url = self.get_url_from_browser(config)
                if url:
                    return url, config.name
        
        return None, None
    
    def is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        if not url:
            return False
        
        # Basic URL format check
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        return url_pattern.match(url) is not None
