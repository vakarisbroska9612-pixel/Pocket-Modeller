[app]
title = Pocket Modeller
package.name = pocketmodeller
package.domain = org.example
source.dir = .
source.include_exts = py
source.exclude_patterns = relay.py
version = 0.1
requirements = python3,kivy==2.3.0,pyjnius,openssl,certifi
orientation = portrait
android.permissions = INTERNET
android.api = 34
android.minapi = 29
android.archs = arm64-v8a
android.accept_sdk_license = True
[buildozer]
log_level = 2
