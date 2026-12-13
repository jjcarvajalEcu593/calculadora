[app]

title = Calculadora
package.name = calculadora
package.domain = org.test
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas
source.exclude_dirs = tests, bin, venv, .git, .github
version = 0.1

requirements = python3,kivy==2.3.1,kivymd==1.2.0,pillow,sqlite3

presplash.filename = %(source.dir)s/calcu.png
icon.filename = %(source.dir)s/calcu.png
orientation = portrait
fullscreen = 0

android.api = 33
android.minapi = 21
android.ndk = 25b
android.ndk_api = 21
android.build_tools_version = 34.0.0
android.accept_sdk_license = True
android.archs = arm64-v8a
android.allow_backup = True
android.release_artifact = aab
android.debug_artifact = apk

[buildozer]

log_level = 2
warn_on_root = 1
