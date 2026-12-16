[app]
p4a.branch = master
title = Pocket Modeller
package.name = pocketmodeller
package.domain = org.example
source.dir = .
source.include_exts = py
source.exclude_patterns = relay.py
version = 0.2
requirements = python3==3.12.10,hostpython3==3.12.10,kivy==2.3.0,pyjnius,openssl,certifi
orientation = portrait
android.permissions = INTERNET
android.api = 34
android.build_tools_version = 35.0.0
android.minapi = 29
android.archs = arm64-v8a
android.accept_sdk_license = True
[buildozer]
log_level = 2
