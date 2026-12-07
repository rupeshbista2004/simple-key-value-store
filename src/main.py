import shlex
from database import Database


def main():
    db = Database("data.db")

    print("Simple Key-Value Store Ready!")

    while True:
        try:
            user_input = input("> ").strip()

            if not user_input:
                continue

            parts = shlex.split(user_input)
            command = parts[0].upper()

            if command == "EXIT":
                print("Goodbye!")
                break

            elif command == "BEGIN" and len(parts) == 1:
                print("OK" if db.begin() else "ERROR: Transaction already active")

            elif command == "COMMIT" and len(parts) == 1:
                print("OK" if db.commit() else "ERROR: No active transaction")

            elif command == "ABORT" and len(parts) == 1:
                print("OK" if db.abort() else "ERROR: No active transaction")

            elif command == "SET" and len(parts) >= 3:
                db.set(parts[1], " ".join(parts[2:]))
                print("OK")

            elif command == "GET" and len(parts) == 2:
                value = db.get(parts[1])
                print(value if value is not None else "")

            elif command == "DEL" and len(parts) == 2:
                print(1 if db.delete(parts[1]) else 0)

            elif command == "EXISTS" and len(parts) == 2:
                print(1 if db.exists(parts[1]) else 0)

            elif command == "MSET" and len(parts) >= 3:
                if (len(parts) - 1) % 2 != 0:
                    print("ERROR: MSET requires key-value pairs")
                    continue

                pairs = []
                for i in range(1, len(parts), 2):
                    pairs.append((parts[i], parts[i + 1]))

                db.mset(pairs)
                print("OK")

            elif command == "MGET" and len(parts) >= 2:
                for value in db.mget(parts[1:]):
                    print(value if value is not None else "(nil)")

            elif command == "EXPIRE" and len(parts) == 3:
                try:
                    seconds = int(parts[2])
                    print(1 if seconds >= 0 and db.expire(parts[1], seconds) else 0)
                except ValueError:
                    print("ERROR: Invalid expiration time")

            elif command == "TTL" and len(parts) == 2:
                print(db.ttl(parts[1]))

            elif command == "RANGE" and len(parts) == 3:
                for key, value in db.range(parts[1], parts[2]):
                    print(key)
                print("END")

            elif command == "FLUSHDB" and len(parts) == 1:
                db.flushdb()
                print("OK")

            elif command == "HSET" and len(parts) == 4:
                print(db.hset(parts[1], parts[2], parts[3]))

            elif command == "HGET" and len(parts) == 3:
                value = db.hget(parts[1], parts[2])
                print(value if value is not None else "(nil)")

            elif command == "HGETALL" and len(parts) == 2:
                for field, value in db.hgetall(parts[1]):
                    print(f"{field} {value}")

            elif command == "LPUSH" and len(parts) >= 3:
                db.lpush(parts[1], parts[2:])
                print("OK")

            elif command == "LPOP" and len(parts) == 2:
                value = db.lpop(parts[1])
                print(value if value is not None else "")

            elif command == "RPUSH" and len(parts) >= 3:
                db.rpush(parts[1], parts[2:])
                print("OK")

            elif command == "LRANGE" and len(parts) == 4:
                try:
                    start = int(parts[2])
                    end = int(parts[3])
                    for value in db.lrange(parts[1], start, end):
                        print(value)
                except ValueError:
                    print("ERROR: Invalid list index")

            elif command == "INCR" and len(parts) == 2:
                print(db.incr(parts[1]))

            elif command == "DECR" and len(parts) == 2:
                print(db.decr(parts[1]))

            else:
                print("ERROR: Invalid command or arguments")

        except (ValueError, KeyError, OSError) as error:
            print(f"ERROR: {error}")


if __name__ == "__main__":
    main()
