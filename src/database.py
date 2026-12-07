import time

from index import Index
from storage import Storage


class Database:
    """Persistent key-value database with advanced data structures."""

    def __init__(self, filename="data.db"):
        self.index = Index()
        self.storage = Storage(filename)
        self.transaction = None
        self.hashes = []
        self.lists = []
        self._recover()

    def _recover(self):
        """Replay saved operations after restarting."""
        for operation in self.storage.replay():
            self._apply(operation)

    def _find_collection(self, collection, key):
        for position, entry in enumerate(collection):
            if entry[0] == key:
                return position
        return -1

    def _apply(self, operation):
        """Apply an operation to memory."""
        command = operation["type"]

        if command == "SET":
            self.index.set(
                operation["key"], operation["value"], operation.get("expires_at")
            )

        elif command == "DEL":
            self.index.delete(operation["key"])

        elif command == "FLUSHDB":
            self.index.clear()
            self.hashes.clear()
            self.lists.clear()

        elif command == "HSET":
            key = operation["key"]
            field = operation["field"]
            value = operation["value"]
            position = self._find_collection(self.hashes, key)

            if position == -1:
                self.hashes.append([key, [[field, value]]])
            else:
                fields = self.hashes[position][1]
                field_position = self._find_collection(fields, field)

                if field_position == -1:
                    fields.append([field, value])
                else:
                    fields[field_position][1] = value

        elif command == "LPUSH":
            key = operation["key"]
            values = operation["values"]
            position = self._find_collection(self.lists, key)

            if position == -1:
                self.lists.append([key, []])
                position = len(self.lists) - 1

            for value in values:
                self.lists[position][1].insert(0, value)

        elif command == "LPOP":
            position = self._find_collection(self.lists, operation["key"])
            if position != -1 and self.lists[position][1]:
                self.lists[position][1].pop(0)

        elif command == "RPUSH":
            key = operation["key"]
            values = operation["values"]
            position = self._find_collection(self.lists, key)

            if position == -1:
                self.lists.append([key, []])
                position = len(self.lists) - 1

            self.lists[position][1].extend(values)

    def _execute(self, operation):
        """Queue an operation or save it immediately."""
        if self.transaction is not None:
            self.transaction.append(operation)
        else:
            self.storage.append(operation)
            self._apply(operation)

    def set(self, key, value):
        operation = {"type": "SET", "key": key, "value": value, "expires_at": None}
        self._execute(operation)

    def get(self, key):
        if self.transaction is not None:
            for operation in reversed(self.transaction):
                if operation["type"] == "SET" and operation["key"] == key:
                    return operation["value"]
                if operation["type"] == "DEL" and operation["key"] == key:
                    return None
                if operation["type"] == "FLUSHDB":
                    return None
        return self.index.get(key)

    def delete(self, key):
        if not self.index.exists(key):
            return False

        self._execute({"type": "DEL", "key": key})
        return True

    def exists(self, key):
        return self.index.exists(key)

    def mset(self, pairs):
        for key, value in pairs:
            self.set(key, value)

    def mget(self, keys):
        return [self.get(key) for key in keys]

    def expire(self, key, seconds):
        value = self.get(key)

        if value is None:
            return False

        operation = {
            "type": "SET",
            "key": key,
            "value": value,
            "expires_at": time.time() + seconds,
        }
        self._execute(operation)
        return True

    def ttl(self, key):
        position = self.index._find_position(key)

        if position == -1:
            return -2

        entry = self.index.entries[position]

        if self.get(key) is None:
            return -2

        if entry[2] is None:
            return -1

        return max(0, int(entry[2] - time.time()))

    def range(self, start, end):
        result = []

        for key in self.index.keys():
            if start <= key and (not end or key <= end):
                result.append((key, self.get(key)))

        return sorted(result)

    def flushdb(self):
        self._execute({"type": "FLUSHDB"})

    def begin(self):
        if self.transaction is not None:
            return False

        self.transaction = []
        return True

    def commit(self):
        if self.transaction is None:
            return False

        for operation in self.transaction:
            self.storage.append(operation)
            self._apply(operation)

        self.transaction = None
        return True

    def abort(self):
        if self.transaction is None:
            return False

        self.transaction = None
        return True

    # HASH OPERATIONS

    def hset(self, key, field, value):
        position = self._find_collection(self.hashes, key)
        is_new = True

        if position != -1:
            fields = self.hashes[position][1]
            if self._find_collection(fields, field) != -1:
                is_new = False

        operation = {"type": "HSET", "key": key, "field": field, "value": value}
        self._execute(operation)
        return 1 if is_new else 0

    def hget(self, key, field):
        position = self._find_collection(self.hashes, key)

        if position == -1:
            return None

        fields = self.hashes[position][1]
        field_position = self._find_collection(fields, field)

        if field_position == -1:
            return None

        return fields[field_position][1]

    def hgetall(self, key):
        position = self._find_collection(self.hashes, key)

        if position == -1:
            return []

        return list(self.hashes[position][1])

    # LIST OPERATIONS

    def lpush(self, key, values):
        operation = {"type": "LPUSH", "key": key, "values": values}
        self._execute(operation)

    def lpop(self, key):
        position = self._find_collection(self.lists, key)
        if position == -1 or not self.lists[position][1]:
            return None
        value = self.lists[position][1][0]
        self._execute({"type": "LPOP", "key": key})
        return value

    def rpush(self, key, values):
        operation = {"type": "RPUSH", "key": key, "values": values}
        self._execute(operation)

    def lrange(self, key, start, end):
        position = self._find_collection(self.lists, key)

        if position == -1:
            return []

        items = self.lists[position][1]
        length = len(items)

        if start < 0:
            start = max(0, length + start)

        if end < 0:
            end = length + end

        if start >= length or end < start:
            return []

        return items[start : min(end + 1, length)]

    # COUNTER OPERATIONS

    def incr(self, key):
        current = self.get(key)

        if current is None:
            current = 0
        else:
            current = int(current)

        new_value = current + 1
        self.set(key, str(new_value))
        return new_value

    def decr(self, key):
        current = self.get(key)

        if current is None:
            current = 0
        else:
            current = int(current)

        new_value = current - 1
        self.set(key, str(new_value))
        return new_value
