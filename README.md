# Simple Key-Value Store

A simple persistent key-value database built using Python.

## Features

- SET, GET, DEL, EXISTS
- MSET and MGET
- Key expiration with EXPIRE and TTL
- RANGE queries
- Transactions: BEGIN, COMMIT, ABORT
- Hash operations: HSET, HGET, HGETALL
- List operations: LPUSH, RPUSH, LRANGE
- Counter operations: INCR and DECR
- FLUSHDB
- Append-only file persistence
- In-memory index implemented using a list
- Automated unit tests

## Requirements

- Python 3

## How to Run

Run the following command from the project folder:

```bash
python3 src/main.py
```

## Example

```text
> SET name Rupesh
OK
> GET name
Rupesh
> EXISTS name
1
> EXIT
Goodbye!
```

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```

## Code Quality

Format the code:

```bash
python3 -m black src tests
```

Check code quality:

```bash
python3 -m flake8 src tests
```

## Storage

The database stores operations in an append-only file named `data.db`.

When the application starts, it replays the saved operations to recover the database state.