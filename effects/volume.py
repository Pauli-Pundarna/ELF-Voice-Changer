import numpy as np


def change_volume(sound, volume):
    """volume: 0 = tyst, 1 = full volym."""
    # clip håller ljudet mellan -1 och 1 så att det aldrig sprakar
    return np.clip(sound * volume, -1, 1)
