"""
Generate a synthetic harp sound for app startup
Creates a pleasant harp-like pluck sound with sweet, flowing melody
"""

import numpy as np
import wave
import struct

def generate_harp_sound(filename="sounds/harp_startup.wav"):
    """Generate sweet, harmonic startup sound - perfect middle ground"""
    
    # Audio parameters
    sample_rate = 44100  # CD quality
    duration = 1.8  # Sweet spot - not too long, not too short
    
    # Sweet harmonic progression in C major (warm and welcoming)
    # C-E-G (major triad) ascending, then gentle resolution to lower note
    # Rhythm: gentle and flowing
    
    notes_and_durations = [
        (261.63, 0.4, 0.08),    # C4 - gentle start
        (329.63, 0.4, 0.08),    # E4 - sweet
        (392.00, 0.5, 0.1),     # G4 - slightly longer (harmony peak)
        (523.25, 0.35, 0.05),   # C5 - bright moment
        (392.00, 0.35, 0.05),   # G4 - back down
        (261.63, 0.5, 0.0),     # C4 - warm, low resolution (held)
    ]
    
    # Generate audio data
    audio_data = np.zeros(int(sample_rate * duration))
    
    current_time = 0
    for freq, note_duration, gap in notes_and_durations:
        start_sample = int(current_time * sample_rate)
        note_samples = int(note_duration * sample_rate)
        start_sample = int(current_time * sample_rate)
        note_samples = int(note_duration * sample_rate)
        note_samples = min(note_samples, len(audio_data) - start_sample)
        
        if note_samples <= 0:
            break
        
        # Time array for this note
        t = np.linspace(0, note_duration, note_samples)
        
        # Generate warm, bell-like sound with rich harmonics
        # Fundamental frequency
        signal = np.sin(2 * np.pi * freq * t)
        
        # Add harmonics for warmth and sweetness
        signal += 0.4 * np.sin(2 * np.pi * freq * 2 * t)    # 2nd harmonic (warmth)
        signal += 0.2 * np.sin(2 * np.pi * freq * 3 * t)    # 3rd harmonic (richness)
        signal += 0.1 * np.sin(2 * np.pi * freq * 4 * t)    # 4th harmonic (sparkle)
        
        # Apply envelope for warm, welcoming feel
        attack_time = 0.02   # Gentle attack
        decay_time = 0.15    # Natural decay
        sustain_level = 0.45 # Comfortable sustain
        release_time = note_duration * 0.4  # Natural release
        
        envelope = np.ones_like(t)
        
        attack_samples = int(attack_time * sample_rate)
        decay_samples = int(decay_time * sample_rate)
        release_samples = int(release_time * sample_rate)
        
        attack_samples = min(attack_samples, len(envelope))
        decay_samples = min(decay_samples, len(envelope) - attack_samples)
        
        # Attack phase (pluck)
        if attack_samples > 0:
            envelope[:attack_samples] = np.linspace(0, 1, attack_samples)
        
        # Decay phase
        decay_end = min(attack_samples + decay_samples, len(envelope))
        if decay_end > attack_samples:
            envelope[attack_samples:decay_end] = np.linspace(1, sustain_level, decay_end - attack_samples)
        
        # Sustain phase
        sustain_end = max(0, len(t) - release_samples)
        if sustain_end > decay_end:
            envelope[decay_end:sustain_end] = sustain_level
        
        # Release phase (long, gentle fade)
        if release_samples > 0 and sustain_end < len(envelope):
            envelope[sustain_end:] = np.linspace(sustain_level, 0, min(release_samples, len(envelope) - sustain_end))
        
        # Apply envelope to signal
        signal *= envelope
        
        # Perfect volume - not too loud, not too quiet
        signal *= 0.22  # 22% volume - sweet and pleasant
        
        # Add to audio data
        end_sample = min(start_sample + note_samples, len(audio_data))
        audio_data[start_sample:end_sample] += signal[:end_sample - start_sample]
        
        # Move to next note
        current_time += note_duration + gap
    
    # Normalize to prevent clipping
    max_val = np.max(np.abs(audio_data))
    if max_val > 0:
        audio_data = audio_data / max_val * 0.65
    
    # Convert to 16-bit PCM
    audio_data = (audio_data * 32767).astype(np.int16)
    
    # Create sounds directory
    import os
    os.makedirs("sounds", exist_ok=True)
    
    # Write WAV file
    with wave.open(filename, 'w') as wav_file:
        # Set parameters: 1 channel (mono), 2 bytes per sample, sample rate
        wav_file.setparams((1, 2, sample_rate, len(audio_data), 'NONE', 'not compressed'))
        
        # Write audio data
        for sample in audio_data:
            wav_file.writeframes(struct.pack('h', sample))
    
    print(f"✓ Harp sound generated: {filename}")
    print(f"  Duration: {duration}s")
    print(f"  Melody: C-E-G-C-G-C (warm resolution to low C)")
    print(f"  Key: C major (bright and positive)")
    print(f"  Style: Sweet, harmonic, balanced")
    print(f"  Volume: Pleasant and welcoming")
    return filename

if __name__ == "__main__":
    print("=" * 60)
    print("Generating Sweet & Harmonic Startup Sound...")
    print("=" * 60)
    
    filename = generate_harp_sound()
    
    print("\n" + "=" * 60)
    print("Testing the sound...")
    print("=" * 60)
    
    # Play the sound
    import winsound
    winsound.PlaySound(filename, winsound.SND_FILENAME)
    
    print("\n✓ Sound test complete!")
    print("Perfect balance: sweet, warm, welcoming, professional")
    print("Let me know if you'd like any adjustments!")
