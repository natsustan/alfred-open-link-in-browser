#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Browser Opener Module
Unified handling for opening URLs in various browsers
"""

import subprocess
import urllib.parse
from typing import Optional
from browser_config import BrowserManager, BrowserConfig


class BrowserOpener:
    """Browser Opener"""
    
    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.browser_manager = BrowserManager()
    
    def validate_and_normalize_url(self, url: str) -> str:
        """Validate and normalize URL format"""
        if not url:
            raise ValueError("URL cannot be empty")
        
        # Ensure URL format is correct
        if not url.startswith(('http://', 'https://')) and not url.startswith('file://'):
            if 'localhost' in url or url.startswith('127.0.0.1') or url.startswith('0.0.0.0'):
                url = 'http://' + url
            else:
                url = 'https://' + url
        
        # Validate URL format
        parsed = urllib.parse.urlparse(url)
        if not parsed.netloc and not parsed.path:
            raise ValueError("Invalid URL format")
        
        return url
    
    def open_with_system_command(self, url: str, bundle_id: str, private_mode: bool = False) -> bool:
        """Open browser using system command"""
        try:
            config = self.browser_manager.get_browser_by_bundle_id(bundle_id)
            if not config:
                return False
            
            cmd = ['open', '-b', bundle_id]
            
            # Add private mode arguments (if supported)
            if private_mode and config.private_mode_args:
                cmd.extend(['--args'] + config.private_mode_args)
            
            cmd.append(url)
            
            subprocess.run(cmd, check=True, timeout=10)
            return True
            
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return False
    
    def open_with_applescript(self, url: str, config: BrowserConfig, private_mode: bool = False) -> bool:
        """Open browser using AppleScript"""
        try:
            if private_mode:
                script = self.browser_manager.generate_private_mode_script(config, url)
            else:
                script = self.browser_manager.generate_applescript_template(config, url)
            
            subprocess.run(['osascript', '-e', script], 
                         check=True, timeout=self.timeout, 
                         capture_output=True, text=True)
            return True
            
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return False
    
    def open_with_generic_method(self, url: str, config: BrowserConfig, private_mode: bool = False) -> bool:
        """Open browser using generic method (keyboard shortcuts)"""
        try:
            # Pre-process URL escaping to avoid backslash issues in f-strings
            escaped_url = url.replace('"', '\\"')
            
            if private_mode:
                script = f'''
                tell application "{config.applescript_name}"
                    activate
                end tell
                tell application "System Events"
                    delay 0.2
                    keystroke "N" using {{shift down, command down}}
                    delay 0.4
                    keystroke "l" using command down
                    delay 0.1
                    keystroke "{escaped_url}"
                    delay 0.1
                    keystroke return
                end tell
                '''
            else:
                script = f'''
                tell application "{config.applescript_name}"
                    activate
                    delay 0.1
                end tell
                tell application "System Events"
                    delay 0.5
                    keystroke "l" using command down
                    delay 0.1
                    keystroke "{escaped_url}"
                    delay 0.1
                    keystroke return
                end tell
                '''
            
            subprocess.run(['osascript', '-e', script], 
                         check=True, timeout=self.timeout)
            return True
            
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return False
    
    def open_with_system_default(self, url: str) -> bool:
        """Open URL using system default method"""
        try:
            subprocess.run(['open', url], check=True, timeout=10)
            return True
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return False
    
    def open_url_in_browser(self, url: str, bundle_id: str, browser_name: str, private_mode: bool = False) -> bool:
        """Open URL in specified browser (main entry method)"""
        
        # Parameter validation
        if not url or not bundle_id:
            print("❌ Error: Missing required parameters")
            return False
        
        # URL processing and validation
        try:
            url = self.validate_and_normalize_url(url)
        except ValueError as e:
            print(f"❌ URL format error: {e}")
            return False
        
        # Get browser configuration
        config = self.browser_manager.get_browser_by_bundle_id(bundle_id)
        if not config:
            print(f"❌ Unsupported browser: {bundle_id}")
            return False
        
        # Display operation info
        mode_text = " (Private)" if private_mode else ""
        print(f"📱 Preparing to open in {browser_name}{mode_text}: {url}")
        print(f"🔧 Browser Bundle ID: {bundle_id}")
        
        # Try multiple methods to open browser
        methods = [
            ("System Command", lambda: self.open_with_system_command(url, bundle_id, private_mode)),
            ("AppleScript", lambda: self.open_with_applescript(url, config, private_mode)),
            ("Generic Method", lambda: self.open_with_generic_method(url, config, private_mode)),
            ("System Default", lambda: self.open_with_system_default(url) if not private_mode else False)
        ]
        
        for method_name, method_func in methods:
            try:
                if method_func():
                    print(f"✅ Successfully opened in {browser_name}{mode_text} via {method_name}: {url}")
                    return True
            except Exception as e:
                print(f"⚠️ {method_name} failed: {e}")
                continue
        
        print(f"❌ Unable to open URL in {browser_name}")
        return False
