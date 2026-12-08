# Indoor-spatial-pathfinding

## Setup and run the program

For setup and running instructions, see the [Running Instruction](docs/run_and_build.md).

## Code Standards

For naming conventions and project structure guidlines, see [Code Standards](docs/code_standards.md).

# Running tests with Pytest

For tests and how to run them, see [Testing](docs/testing.md)

This project uses pytest for unit testing and integration testing. To run, use the following command:

```bash
docker compose run --rm --no-deps --entrypoint python py -m pytest -q tests
```