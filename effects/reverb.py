import numpy as np

# Fyra ekon med olika längd (i samples) blir tillsammans ett enkelt reverb
ECHO_LENGTHS = [1557, 1617, 1491, 1422]
FEEDBACK = 0.75  # hur mycket av ekot som kommer tillbaka


class Reverb:
    """Får rösten att låta som i ett stort rum."""

    def __init__(self):
        self.echoes = [np.zeros(length) for length in ECHO_LENGTHS]

    def process(self, sound, mix):
        # mix: 0 = bara vanlig röst, 100 = bara eko
        if mix == 0:
            return sound

        n = len(sound)
        wet = np.zeros(n)
        for i, echo in enumerate(self.echoes):
            # Ljudet nu + en tystare kopia av det som hördes lite tidigare
            new = sound + FEEDBACK * echo[:n]
            self.echoes[i] = np.concatenate([echo[n:], new])
            wet += new

        amount = mix / 100
        return sound * (1 - amount) + wet * 0.15 * amount
