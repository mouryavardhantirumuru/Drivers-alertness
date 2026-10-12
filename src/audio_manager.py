"""
Audio Manager for Driver Alertness Monitoring System
Handles multi-tier sound playback with Pygame Mixer and winsound fallback.
"""

import os
import wave
import math
import struct
import threading
import pygame

class AudioManager:
    def __init__(self, primary_path=None):
        self.muted = False
        self.alarm_playing = False
        self.sound = None
        self.use_winsound = False

        # Initialize pygame mixer safely
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        except Exception as e:
            print(f"[AudioManager] Pygame mixer init warning: {e}")

        # Search order for alarm sound
        paths_to_try = [
            primary_path,
            os.path.join(os.path.dirname(__file__), "..", "assets", "alarm.wav"),
            r"C:\Users\tmvar\Downloads\alarm.wav.wav",
            os.path.join(os.getcwd(), "assets", "alarm.wav"),
            "alarm.wav"
        ]

        loaded = False
        for path in paths_to_try:
            if path and os.path.exists(path):
                try:
                    self.sound = pygame.mixer.Sound(path)
                    print(f"[AudioManager] Loaded alarm audio from: {path}")
                    loaded = True
                    break
                except Exception as e:
                    print(f"[AudioManager] Failed to load {path}: {e}")

        if not loaded:
            # Generate a clean emergency siren WAV locally
            synthetic_path = os.path.join(os.path.dirname(__file__), "..", "assets", "alarm.wav")
            synthetic_path = os.path.abspath(synthetic_path)
            self._generate_siren_wav(synthetic_path)
            try:
                self.sound = pygame.mixer.Sound(synthetic_path)
                print(f"[AudioManager] Generated and loaded synthetic siren at: {synthetic_path}")
                loaded = True
            except Exception:
                self.use_winsound = True
                print("[AudioManager] Falling back to Windows system beeps.")

    def _generate_siren_wav(self, filepath, duration_sec=1.5, sample_rate=44100):
        """Generates a pulsing 880Hz - 1320Hz alarm sound file"""
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            n_samples = int(duration_sec * sample_rate)
            wav_file = wave.open(filepath, 'w')
            wav_file.setparams((1, 2, sample_rate, n_samples, 'NONE', 'not compressed'))

            values = []
            for i in range(n_samples):
                t = i / sample_rate
                # Frequency sweeps between 800Hz and 1200Hz every 0.3s
                freq = 900 + 300 * math.sin(2 * math.pi * 3.33 * t)
                sample = int(16000 * math.sin(2 * math.pi * freq * t))
                values.append(struct.pack('<h', sample))

            wav_file.writeframes(b''.join(values))
            wav_file.close()
        except Exception as e:
            print(f"[AudioManager] Error generating siren wav: {e}")

    def play_alarm(self):
        """Starts alarm playback continuously if not already sounding and not muted"""
        if self.muted:
            return

        if not self.alarm_playing:
            self.alarm_playing = True
            if self.sound:
                try:
                    self.sound.play(loops=-1)
                except Exception as e:
                    print(f"[AudioManager] Pygame play error: {e}")
            elif self.use_winsound:
                threading.Thread(target=self._beep_worker, daemon=True).start()

    def stop_alarm(self):
        """Stops the alarm immediately"""
        if self.alarm_playing:
            self.alarm_playing = False
            if self.sound:
                try:
                    self.sound.stop()
                except Exception:
                    pass

    def _beep_worker(self):
        try:
            import winsound
            while self.alarm_playing and not self.muted:
                winsound.Beep(1200, 300)
                if not self.alarm_playing:
                    break
                winsound.Beep(900, 300)
        except Exception:
            pass

    def toggle_mute(self):
        """Toggles audio mute state"""
        self.muted = not self.muted
        if self.muted:
            self.stop_alarm()
        return self.muted
