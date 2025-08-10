#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Browser Configuration and Tools Module
Unified management of all browser-related configurations and operations
"""

import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass
class BrowserConfig:
    """Browser Configuration Class"""
    name: str
    bundle_id: str
    path: str
    icon_path: str
    applescript_name: str
    private_mode_args: Optional[List[str]] = None
    private_mode_script: Optional[str] = None
    supports_direct_url: bool = True


class BrowserManager:
    """Browser Manager"""
    
    # Browser configuration definitions
    BROWSER_CONFIGS = {
        "safari": BrowserConfig(
            name="Safari",
            bundle_id="com.apple.Safari",
            path="/Applications/Safari.app",
            icon_path="/Applications/Safari.app/Contents/Resources/compass.icns",
            applescript_name="Safari",
            private_mode_script="keystroke \"N\" using {shift down, command down}"
        ),
        "chrome": BrowserConfig(
            name="Google Chrome",
            bundle_id="com.google.Chrome", 
            path="/Applications/Google Chrome.app",
            icon_path="/Applications/Google Chrome.app/Contents/Resources/app.icns",
            applescript_name="Google Chrome",
            private_mode_args=["--incognito"]
        ),
        "firefox": BrowserConfig(
            name="Firefox",
            bundle_id="org.mozilla.firefox",
            path="/Applications/Firefox.app",
            icon_path="/Applications/Firefox.app/Contents/Resources/firefox.icns", 
            applescript_name="Firefox",
            private_mode_args=["--private-window"],
            supports_direct_url=False  # Firefox requires special handling
        ),
        "edge": BrowserConfig(
            name="Microsoft Edge",
            bundle_id="com.microsoft.edgemac",
            path="/Applications/Microsoft Edge.app",
            icon_path="/Applications/Microsoft Edge.app/Contents/Resources/app.icns",
            applescript_name="Microsoft Edge", 
            private_mode_args=["--inprivate"]
        ),
        "arc": BrowserConfig(
            name="Arc",
            bundle_id="company.thebrowser.Browser",
            path="/Applications/Arc.app",
            icon_path="/Applications/Arc.app/Contents/Resources/AppIcon.icns",
            applescript_name="Arc",
            private_mode_script="keystroke \"N\" using {shift down, command down}"
        ),
        "opera": BrowserConfig(
            name="Opera",
            bundle_id="com.operasoftware.Opera",
            path="/Applications/Opera.app", 
            icon_path="/Applications/Opera.app/Contents/Resources/AppIcon.icns",
            applescript_name="Opera",
            private_mode_args=["--private"]
        ),
        "brave": BrowserConfig(
            name="Brave Browser",
            bundle_id="com.brave.Browser",
            path="/Applications/Brave Browser.app",
            icon_path="/Applications/Brave Browser.app/Contents/Resources/app.icns",
            applescript_name="Brave Browser",
            private_mode_args=["--incognito"]
        ),
        "vivaldi": BrowserConfig(
            name="Vivaldi",
            bundle_id="com.vivaldi.Vivaldi",
            path="/Applications/Vivaldi.app",
            icon_path="/Applications/Vivaldi.app/Contents/Resources/app.icns",
            applescript_name="Vivaldi",
            private_mode_args=["--incognito"]
        )
    }
    
    @classmethod
    def get_browser_by_bundle_id(cls, bundle_id: str) -> Optional[BrowserConfig]:
        """Get browser configuration by bundle_id"""
        for config in cls.BROWSER_CONFIGS.values():
            if config.bundle_id == bundle_id:
                return config
        return None
    
    @classmethod
    def get_browser_by_name(cls, name: str) -> Optional[BrowserConfig]:
        """Get browser configuration by name"""
        name_lower = name.lower()
        for key, config in cls.BROWSER_CONFIGS.items():
            if key in name_lower or config.name.lower() in name_lower:
                return config
        return None
    
    @classmethod
    def get_installed_browsers(cls) -> List[BrowserConfig]:
        """Get list of installed browsers"""
        installed = []
        
        for config in cls.BROWSER_CONFIGS.values():
            if os.path.exists(config.path):
                # Check if icon file exists, use default icon if not
                if not os.path.exists(config.icon_path):
                    config.icon_path = "/System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/GenericApplicationIcon.icns"
                installed.append(config)
        
        return installed
    
    @classmethod
    def generate_applescript_template(cls, config: BrowserConfig, url: str) -> str:
        """Generate standard AppleScript template"""
        escaped_url = url.replace('"', '\\"')
        
        return f'''
        tell application "{config.applescript_name}"
            activate
            delay 0.1
            open location "{escaped_url}"
        end tell
        '''
    
    @classmethod
    def generate_private_mode_script(cls, config: BrowserConfig, url: str) -> str:
        """Generate private mode AppleScript"""
        escaped_url = url.replace('"', '\\"')
        
        if config.private_mode_script:
            if config.name == "Safari":
                return f'''
                tell application "Safari" to activate
                tell application "System Events"
                    delay 0.1
                    {config.private_mode_script}
                    delay 0.5
                    keystroke "l" using command down
                    delay 0.1
                    keystroke "{escaped_url}"
                    delay 0.1
                    keystroke return
                end tell
                '''
            elif config.name == "Arc":
                return f'''
                tell application "Arc"
                    activate
                end tell
                tell application "System Events"
                    delay 0.1
                    {config.private_mode_script}
                    delay 0.2
                end tell
                tell application "Arc"
                    delay 0.1
                    try
                        open location "{escaped_url}"
                    end try
                end tell
                '''
        
        # Generic private mode script
        return f'''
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
