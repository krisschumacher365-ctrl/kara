"""
Generate a simple startup chime
Clean, pleasant tones - not harp-like
"""

import numpy as np
import wave
import struct

def generate_startup_sound(filename="sounds/harp_startup.wav"):
    """Generate a simple, clean startup chime - just a few pleasant notes"""
    
    # Audio parameters
    sample_rate = 44100
    duration = 0.8  # Quick and simple
    
    # Simple 3-note chime: G-C-E (pleasant ascending)
    notes = [
        (392.00, 0.25),   # G4 
        (523.25, 0.25),   # C5
        (659.25, 0.3),    # E5
    ]
    
    audio_data = np.zeros(int(sample_rate * duration))
    
    start_time = 0
    for freq, note_len in notes:
        start_sample = int(start_time * sample_rate)
        samples = int(note_len * sample_rate)
        
        t = np.linspace(0, note_len, samples)
        
        # Simple sine wave - clean tone
        signal = np.sin(2 * np.pi * freq * t)
        
        # Add just one harmonic for slight richness
        signal += 0.3 * np.sin(2 * np.pi * freq * 2 * t)
        
        # Simple envelope (fade in and out)
        envelope = np.ones_like(t)
        fade_samples = int(0.02 * sample_rate)
        
        # Quick fade in
        envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
        
        # Gentle fade out
        fade_out_samples = int(note_len * 0.4 * sample_rate)
        envelope[-fade_out_samples:] = np.linspace(1, 0, fade_out_samples)
        
        signal *= envelope * 0.3  # Nice volume
        
        # Add to audio
        end_sample = min(start_sample + samples, len(audio_data))
        audio_data[start_sample:end_sample] += signal[:end_sample - start_sample]
        
        start_time += note_len * 0.85  # Small overlap
    
    # Normalize
    max_val = np.max(np.abs(audio_data))
    if max_val > 0:
        audio_data = audio_data / max_val * 0.6
    
    # Convert to 16-bit
    audio_data = (audio_data * 32767).astype(np.int16)
    
    # Create directory
    import os
    os.makedirs("sounds", exist_ok=True)
    
    # Write WAV
    with wave.open(filename, 'w') as wav_file:
        wav_file.setparams((1, 2, sample_rate, len(audio_data), 'NONE', 'not compressed'))
        for sample in audio_data:
            wav_file.writeframes(struct.pack('h', sample))
    
    print(f"✓ Startup chime generated: {filename}")
    print(f"  Duration: {duration}s")
    print(f"  Notes: G-C-E (simple, pleasant)")
    print(f"  Style: Clean startup chime")
    return filename

if __name__ == "__main__":
    print("=" * 60)
    print("Generating Simple Startup Chime...")
    print("=" * 60)
    
    filename = generate_startup_sound()
    
    print("\n" + "=" * 60)
    print("Testing the sound...")
    print("=" * 60)
    
    import winsound
    winsound.PlaySound(filename, winsound.SND_FILENAME)
    
    print("\n✓ Simple and clean!")
