[app]
title = petyar
icon.filename = %(source.dir)s/icon.png
package.name = petyar
package.domain = ir.example
source.dir = .
source.include_exts = py,ttf,txt,png
version = 0.1
requirements = python3,kivy==2.3.0,arabic-reshaper,python-bidi==0.4.2,six
orientation = portrait
fullscreen = 0
android.api = 35
android.ndk = 25b
p4a.branch = v2024.01.21
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
