import json
import os


class Storage:
    """Append-only file storage for database operations."""

    def __init__(self, filename="data.db"):
        self.filename = filename

        # Create the database file if it doesn't exist.
        if not os.path.exists(self.filename):
            with open(self.filename, "w", encoding="utf-8"):
                pass

    def append(self, operation):
        """Append one operation to the database file."""
        with open(self.filename, "a", encoding="utf-8") as file:
            file.write(json.dumps(operation) + "\n")
            file.flush()
            os.fsync(file.fileno())

    def replay(self):
        """Read all stored operations after restarting."""
        operations = []

        with open(self.filename, "r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    operations.append(json.loads(line))

        return operations

    def clear(self):
        """Empty the database file."""
        with open(self.filename, "w", encoding="utf-8"):
            pass
