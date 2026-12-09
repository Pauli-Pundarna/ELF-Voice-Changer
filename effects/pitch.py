import numpy as np

WINDOW = 2048  # hur långt bakåt (i samples) vi läser ljud


class Pitch:
    """Gör rösten ljusare eller mörkare."""

    def __init__(self):
        self.history = np.zeros(WINDOW + 2)  # ljudet från förra blocket
        self.phase = 0.0

    def process(self, sound, cents, rate=1.0):
        # 1200 cents = en oktav = dubbla frekvensen
        factor = 2 ** (cents / 1200) * rate
        buffer = np.concatenate([self.history, sound])
        self.history = buffer[-len(self.history):]

        if factor == 1:
            return sound

        # Två "läshuvuden" läser ljudet lite för snabbt (ljusare) eller för långsamt (mörkare).
        # När ett huvud hoppar tillbaka tonas det ut och det andra tar över, så att man inte hör hacket.
        n = len(sound)
        steps = np.arange(n)
        result = np.zeros(n)
        for offset in (0.0, 0.5):
            phase = (self.phase + offset + steps * (1 - factor) / WINDOW) % 1
            position = len(self.history) + steps - 1 - phase * WINDOW
            index = position.astype(int)
            between = position - index
            sample = buffer[index] * (1 - between) + buffer[index + 1] * between
            result += sample * np.sin(np.pi * phase) ** 2

        self.phase = (self.phase + n * (1 - factor) / WINDOW) % 1
        return result
