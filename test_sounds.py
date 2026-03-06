"""
Sound Test Utility - Greek Pantheon Theme (Soft & Subtle Version)
Test different startup sounds for the business app
"""

import winsound
import time

def play_sound_1():
    """Option 1: Soft Welcome (Very gentle ascending)"""
    print("Playing: Soft Welcome")
    # Much quieter, shorter durations
    winsound.Beep(523, 60)   # C (very brief)
    time.sleep(0.02)
    winsound.Beep(659, 60)   # E
    time.sleep(0.02)
    winsound.Beep(784, 80)   # G (slightly longer finish)

def play_sound_2():
    """Option 2: Whisper Chime (Barely audible)"""
    print("Playing: Whisper Chime")
    winsound.Beep(880, 50)
    time.sleep(0.1)
    winsound.Beep(1047, 70)

def play_sound_3():
    """Option 3: Gentle Notification (Two soft tones)"""
    print("Playing: Gentle Notification")
    winsound.Beep(784, 70)
    time.sleep(0.08)
    winsound.Beep(659, 90)

def play_sound_4():
    """Option 4: Quick Tick (Minimal single tone)"""
    print("Playing: Quick Tick")
    winsound.Beep(1047, 40)  # Very brief, high pitch

def play_sound_5():
    """Option 5: Smooth Fade (Three quick soft notes)"""
    print("Playing: Smooth Fade")
    winsound.Beep(659, 50)
    time.sleep(0.01)
    winsound.Beep(698, 50)
    time.sleep(0.01)
    winsound.Beep(784, 60)

def play_sound_6():
    """Option 6: Silent Ready (Ultra minimal)"""
    print("Playing: Silent Ready")
    winsound.Beep(1319, 35)  # Very high, very brief

def play_sound_7():
    """Option 7: Ambient Ding (Soft bell-like)"""
    print("Playing: Ambient Ding")
    winsound.Beep(1047, 55)
    time.sleep(0.03)
    winsound.Beep(880, 55)

def play_sound_8():
    """Option 8: No Sound (Completely silent startup)"""
    print("Playing: No Sound (Silent)")
    # Just silence - app opens without any sound

print("=" * 60)
print("K.A.R. & Athena Holdings - Soft Startup Sound Test")
print("=" * 60)
print("\nTesting 8 SUBTLE startup sounds (much quieter)...\n")

sounds = [
    play_sound_1,
    play_sound_2,
    play_sound_3,
    play_sound_4,
    play_sound_5,
    play_sound_6,
    play_sound_7,
    play_sound_8
]

for i, sound_func in enumerate(sounds, 1):
    print(f"\n--- Sound {i} ---")
    sound_func()
    time.sleep(2)  # Longer pause between tests

print("\n" + "=" * 60)
print("Test complete! These should be much gentler.")
print("=" * 60)
print("\nRecommendations:")
print("  - Sound 1 (Soft Welcome): Brief, pleasant melody")
print("  - Sound 2 (Whisper Chime): Very subtle two-tone")
print("  - Sound 4 (Quick Tick): Ultra-minimal single blip")
print("  - Sound 8 (No Sound): Completely silent startup")
print("\nOr would you prefer using a .wav file with actual")
print("instrument sounds instead of computer beeps?")

