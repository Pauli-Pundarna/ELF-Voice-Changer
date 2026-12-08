import sounddevice as sd

from effects.pitch import Pitch
from effects.reverb import Reverb
from effects.volume import change_volume

BLOCK_SIZE = 512  # hur många samples som behandlas åt gången


def find_input_devices():
    """Lista med (nummer, namn) för alla mikrofoner."""
    devices = []
    for index, device in enumerate(sd.query_devices()):
        if device["max_input_channels"] > 0:
            devices.append((index, device["name"]))
    return devices


def find_output_devices():
    """Lista med (nummer, namn) för alla högtalare och hörlurar."""
    devices = []
    for index, device in enumerate(sd.query_devices()):
        if device["max_output_channels"] > 0:
            devices.append((index, device["name"]))
    return devices


class VoiceEngine:
    """Tar ljud från mikrofonen, lägger på effekter och spelar upp det."""

    def __init__(self):
        self.mode = "off"  # "off", "monitor" (hör dig själv) eller "effect"
        self.error_message = ""
        self.active_preset = None

        self.pitch = 0            # cents, -2400 ... 2400
        self.rate = 1.0           # 0.5 ... 2.0
        self.reverb = 0           # procent, 0 ... 100
        self.output_volume = 0.8  # 0 ... 1

        self.input_device = sd.default.device[0]   # datorns förvalda mikrofon
        self.output_device = sd.default.device[1]  # datorns förvalda högtalare
        self.stream = None

    def start(self, mode):
        try:
            if self.stream is None:
                self.open_stream()
            self.mode = mode
            self.error_message = ""
        except Exception as error:
            self.stop()
            self.error_message = f"Kunde inte starta ljudet: {error}"

    def stop(self):
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        self.mode = "off"

    def open_stream(self):
        # Nya effekter varje gång så att inget gammalt ljud ligger kvar
        self.pitch_effect = Pitch()
        self.reverb_effect = Reverb()

        output_channels = min(2, sd.query_devices(self.output_device)["max_output_channels"])
        sample_rate = sd.query_devices(self.input_device)["default_samplerate"]
        self.stream = sd.Stream(
            device=(self.input_device, self.output_device),
            samplerate=sample_rate,
            blocksize=BLOCK_SIZE,
            channels=(1, output_channels),
            callback=self.process_audio,
        )
        self.stream.start()

    def apply_preset(self, preset):
        self.active_preset = preset
        self.pitch = preset["pitch"]
        self.rate = preset["rate"]
        self.reverb = preset["reverb"]

    def set_input_device(self, index):
        self.input_device = index
        self.restart()

    def set_output_device(self, index):
        self.output_device = index
        self.restart()

    def restart(self):
        previous_mode = self.mode
        self.stop()
        if previous_mode != "off":
            self.start(previous_mode)

    def process_audio(self, indata, outdata, frames, time, status):
        # Körs automatiskt för varje litet block ljud medan ljudet är på
        try:
            sound = indata[:, 0].copy()
            if self.mode == "effect":
                sound = self.pitch_effect.process(sound, self.pitch, self.rate)
                sound = self.reverb_effect.process(sound, self.reverb)
            sound = change_volume(sound, self.output_volume)
            outdata[:] = sound.reshape(-1, 1)
        except Exception:
            outdata.fill(0)  # hellre tyst en stund än att programmet kraschar
