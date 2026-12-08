[← Back to project README](../README.md)

# Running Tests with Pytest

This project uses pytest for unit and integration testing.

Run all commands from the project root with Docker running.

If the Python image is not up to date, rebuild it:

```bash
docker compose build py
```

### Unit Tests

Run all unit tests:

```bash
docker compose run --rm --no-deps --entrypoint python py -m pytest tests/unit_test/test_map_routing.py -v
```

### Integration Tests

Run all integration tests:

```bash
docker compose run --rm --entrypoint python py -m pytest tests/integration/ -v -s
```

Run tests for a specific component:

```bash
docker compose run --rm --entrypoint python py -m pytest tests/integration/test_interpreter.py -v -s
```

Run a specific test function:

```bash
docker compose run --rm --entrypoint python py -m pytest tests/integration/test_interpreter.py::test_interpreter_room_number -v -s
```

### Test Options

- `-v`: Display the result of each individual test.
- `-s`: Display print statements and debug output.
- `--no-deps`: Run without starting dependent Docker services.