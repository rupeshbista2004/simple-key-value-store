import time


class Index:
    """In-memory index using a list instead of a dictionary."""

    def __init__(self):
        self.entries = []

    def _find_position(self, key):
        for i, entry in enumerate(self.entries):
            if entry[0] == key:
                return i
        return -1

    def set(self, key, value, expires_at=None):
        position = self._find_position(key)
        entry = [key, value, expires_at]

        if position == -1:
            self.entries.append(entry)
        else:
            self.entries[position] = entry

    def get(self, key):
        position = self._find_position(key)

        if position == -1:
            return None

        entry = self.entries[position]

        if entry[2] is not None and time.time() >= entry[2]:
            self.delete(key)
            return None

        return entry[1]

    def delete(self, key):
        position = self._find_position(key)

        if position == -1:
            return False

        self.entries.pop(position)
        return True

    def exists(self, key):
        return self.get(key) is not None

    def keys(self):
        active_keys = []

        for entry in self.entries:
            if self.get(entry[0]) is not None:
                active_keys.append(entry[0])

        return active_keys

    def clear(self):
        self.entries.clear()
