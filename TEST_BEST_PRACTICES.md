# VibeTerminal Testing Best Practices

## Quick Reference

### Running Tests

```bash
# All tests with coverage
pytest tests/ -v --cov=src/vibeterminal --cov-report=term-missing

# Only unit tests (fast)
pytest tests/unit/ -v

# Single test
pytest tests/unit/test_ansi_to_rich.py::TestConvertPyteColorToRich::test_standard_ansi_colors -v

# Tests by marker
pytest tests/ -m unit  # Only unit tests
pytest tests/ -m integration  # Only integration tests

# Coverage report
pytest tests/ --cov=src/vibeterminal --cov-report=html
# Then open htmlcov/index.html
```

### Test Structure Template

```python
"""Module docstring explaining what's tested."""

import pytest
from module_to_test import function_or_class


class TestSpecificFeature:
    """Tests for a specific feature/function."""

    @pytest.mark.unit
    def test_normal_case(self) -> None:
        """Test normal/happy path behavior."""
        result = function_or_class(valid_input)
        assert result == expected_value

    @pytest.mark.unit
    def test_edge_case(self) -> None:
        """Test boundary conditions."""
        result = function_or_class(boundary_input)
        assert result == expected_edge_behavior

    @pytest.mark.unit
    def test_error_case(self) -> None:
        """Test error handling."""
        with pytest.raises(ExpectedError):
            function_or_class(invalid_input)
```

## Writing Tests - Do's and Don'ts

### DO

✅ **Write focused tests**
```python
def test_add_positive_numbers(self) -> None:
    """Test adding two positive numbers."""
    assert add(2, 3) == 5
```

✅ **Use descriptive names**
```python
def test_extract_command_with_pipes_and_redirects(self) -> None:
    """Test realistic command with pipes and redirects."""
    # Clear what's being tested
```

✅ **One assertion per test** (generally)
```python
def test_color_conversion(self) -> None:
    """Test ANSI color to Rich conversion."""
    result = convert_color(1)
    assert result == "red"  # Single focused assertion
```

✅ **Use fixtures for setup**
```python
def test_with_fixture(self, plain_char: MockPyteChar) -> None:
    """Use fixture for common setup."""
    style = convert_pyte_char_to_style(plain_char)
    assert style.color is None
```

✅ **Test error cases**
```python
@pytest.mark.unit
def test_invalid_input_raises_error(self) -> None:
    """Test error handling for invalid input."""
    with pytest.raises(ValueError, match="positive"):
        function(negative_value)
```

✅ **Add type hints**
```python
def test_function(self, fixture: FixtureType) -> None:
    """Type hints make tests self-documenting."""
    pass
```

### DON'T

❌ **Don't test implementation details**
```python
# Bad: Testing internal state
def test_color_cache(self) -> None:
    converter._color_cache[1] = "red"  # Testing internals
    assert len(converter._color_cache) == 1
```

❌ **Don't write tests without names**
```python
# Bad: Non-descriptive name
def test_color(self) -> None:
    pass
```

❌ **Don't mix multiple behaviors**
```python
# Bad: Multiple assertions testing different things
def test_everything(self) -> None:
    result = function()
    assert result.color == "red"
    assert result.bold == True
    assert result.size == 10
    # Test these separately instead
```

❌ **Don't create side effects**
```python
# Bad: Test modifies shared state
def test_without_cleanup(self) -> None:
    global_state.value = 100
    # Other tests affected!
```

❌ **Don't write slow tests**
```python
# Bad: 10-second sleep for no reason
def test_something(self) -> None:
    time.sleep(10)  # Only if necessary for actual timing test
```

## Fixture Patterns

### Simple Mock Fixture

```python
@pytest.fixture
def simple_mock(self) -> Mock:
    """Fixture providing a simple mock."""
    mock = Mock()
    mock.method.return_value = "value"
    return mock
```

### Parametrized Fixture

```python
@pytest.fixture(params=[1, 2, 3])
def color_index(request: Any) -> int:
    """Fixture providing multiple values."""
    return request.param

def test_with_params(self, color_index: int) -> None:
    """Test with multiple values."""
    result = convert_color(color_index)
    assert result is not None
```

### Fixture with Setup/Teardown

```python
@pytest.fixture
def managed_resource() -> Generator[Resource, None, None]:
    """Fixture with cleanup."""
    resource = Resource()
    yield resource
    resource.cleanup()

def test_with_cleanup(self, managed_resource: Resource) -> None:
    """Resource automatically cleaned up after test."""
    assert managed_resource.is_valid()
```

## Error Testing Patterns

### Testing Exceptions

```python
# Simple case
with pytest.raises(ValueError):
    function(invalid)

# With message matching
with pytest.raises(ValueError, match="positive"):
    function(negative)

# Access exception info
with pytest.raises(ValueError) as exc_info:
    function(invalid)
assert "specific" in str(exc_info.value)
```

### Testing Warning

```python
with pytest.warns(DeprecationWarning):
    deprecated_function()
```

## Mock Patterns

### Simple Mock

```python
from unittest.mock import Mock

mock_screen = Mock()
mock_screen.lines = 24
mock_screen.display = [("line", "content")]
```

### Mock with Side Effect

```python
from unittest.mock import Mock

mock_process = Mock()
mock_process.read.side_effect = ["data1", "data2", ""]
```

### Verify Mock Calls

```python
mock_obj.method.assert_called_once_with(arg1, arg2)
mock_obj.method.assert_called_with(arg1)
mock_obj.method.assert_not_called()
assert mock_obj.method.call_count == 3
```

## Test Organization

### By Behavior (Recommended)

```
tests/unit/test_module.py
├── TestClass1Behavior1
│   ├── test_normal_case
│   ├── test_edge_case
│   └── test_error_case
├── TestClass1Behavior2
│   ├── test_normal_case
│   └── test_edge_case
└── TestClass2Behavior1
    └── test_normal_case
```

### Example Structure

```python
class TestConvertPyteColorToRich:  # Feature/function
    """Tests for color conversion."""

    @pytest.mark.unit
    def test_standard_ansi_colors(self) -> None:
        """Test colors 0-7."""
        pass

    @pytest.mark.unit
    def test_bright_colors(self) -> None:
        """Test colors 8-15."""
        pass

    @pytest.mark.unit
    def test_256_color_palette(self) -> None:
        """Test colors 16-255."""
        pass

class TestAnsiToRichConverter:  # Another feature/class
    """Tests for converter class."""
    pass
```

## Assertion Best Practices

### Use Specific Assertions

```python
# ✅ Good: Clear and specific
assert color == "red"
assert isinstance(style, Style)
assert len(result) == 3

# ❌ Avoid: Vague
assert color  # What about color?
assert style  # What about style?
```

### Use pytest Features

```python
# ✅ Use pytest features
with pytest.raises(ValueError, match="pattern"):
    function()

# ❌ Don't use assert
try:
    function()
except ValueError:
    pass  # Unclear if error was expected
```

### Compare Correctly

```python
# ✅ Comparison types
assert result == expected
assert item in collection
assert os.path.exists(path)
assert result is None
assert result is not None

# Strings
assert "substring" in "full string"
assert line.startswith("prefix")
assert line.endswith("suffix")
```

## Performance Considerations

### Test Speed Targets

```
Unit tests:     < 1ms each (100 tests < 100ms)
Integration:    < 100ms each (10 tests < 1s)
E2E tests:      < 1s each (5 tests < 5s)
Total suite:    < 10 seconds with coverage
```

### Optimization Techniques

```python
# ❌ Slow: Real I/O
def test_file_read(self) -> None:
    with open("/tmp/test.txt") as f:
        data = f.read()

# ✅ Fast: Mock I/O
def test_file_read(self, mock_file: Mock) -> None:
    mock_file.read.return_value = "data"

# ❌ Slow: Real network
def test_api_call(self) -> None:
    response = requests.get("https://api.example.com")

# ✅ Fast: Mock network
def test_api_call(self, mock_response: Mock) -> None:
    mock_response.status_code = 200

# ❌ Slow: Real processes
def test_command(self) -> None:
    subprocess.run(["sleep", "1"])

# ✅ Fast: Mock process
def test_command(self, mock_process: Mock) -> None:
    mock_process.returncode = 0
```

## Coverage Analysis

### Understanding Coverage

```
Statement Coverage:  Lines of code executed
Branch Coverage:     All if/else paths taken
Function Coverage:   All functions called
```

### Improving Coverage

```bash
# See what's not covered
pytest tests/ --cov=src/vibeterminal --cov-report=term-missing

# HTML report (more readable)
pytest tests/ --cov=src/vibeterminal --cov-report=html
open htmlcov/index.html

# Coverage by file
pytest tests/ --cov=src/vibeterminal --cov-report=term-missing:skip-covered
```

### Coverage Targets

| Component | Target | Why |
|-----------|--------|-----|
| Core logic | 90% | Critical for correctness |
| Utils | 85% | Important helper functions |
| Error paths | 80% | Error handling validation |
| Edge cases | 75% | Rare but important |

## Debugging Tests

### Print Debugging

```python
def test_something(self) -> None:
    """Test with debug output."""
    result = function()
    print(f"Result: {result}")  # Visible with pytest -s
    assert result == expected
```

### Run with Debugging

```bash
# Show print statements
pytest tests/unit/test_module.py -s

# Drop into debugger on failure
pytest tests/unit/test_module.py --pdb

# Drop into debugger at start
pytest tests/unit/test_module.py --trace

# Verbose output
pytest tests/unit/test_module.py -vv

# Show locals on failure
pytest tests/unit/test_module.py -l
```

### Using pytest Logging

```python
def test_with_logging(self, caplog: LogCaptureFixture) -> None:
    """Test with logging capture."""
    function()
    assert "expected message" in caplog.text
```

## Continuous Integration

### GitHub Actions Example

```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: "3.11"
      - run: pip install -e ".[dev]"
      - run: pytest tests/ --cov=src/vibeterminal
```

## Common Pitfalls

### Pitfall 1: Flaky Tests

```python
# ❌ Flaky: Timing-dependent
def test_async_function(self) -> None:
    function()
    time.sleep(0.1)  # Might not be enough
    assert result == expected

# ✅ Reliable: Proper waits
def test_async_function(self) -> None:
    function()
    assert wait_for(lambda: result == expected, timeout=1.0)
```

### Pitfall 2: Test Interdependence

```python
# ❌ Bad: Tests depend on order
counter = 0

def test_first(self) -> None:
    global counter
    counter += 1

def test_second(self) -> None:
    assert counter == 1  # Fails if run first

# ✅ Good: Independent tests
def test_increment(self) -> None:
    assert increment(0) == 1

def test_decrement(self) -> None:
    assert decrement(1) == 0
```

### Pitfall 3: Over-mocking

```python
# ❌ Too many mocks - test doesn't validate integration
def test_function(self, mock1: Mock, mock2: Mock, ...) -> None:
    # Everything mocked, not testing real behavior

# ✅ Mock only external dependencies
def test_function(self, mock_external_service: Mock) -> None:
    # Test real logic, mock only external calls
```

## Useful pytest Plugins

### Install

```bash
pip install pytest-cov pytest-asyncio pytest-timeout pytest-xdist
```

### Usage

```bash
# Run tests in parallel
pytest tests/ -n auto

# Set timeout per test
pytest tests/ --timeout=10

# Run async tests
pytest tests/unit/test_async.py -v

# Coverage with HTML report
pytest tests/ --cov=src/vibeterminal --cov-report=html
```

## Resources

- [pytest Documentation](https://docs.pytest.org/)
- [pytest Fixtures](https://docs.pytest.org/en/stable/fixture.html)
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [pytest Best Practices](https://docs.pytest.org/en/stable/goodpractices.html)

## Checklists

### Before Committing Code

- [ ] All tests pass: `pytest tests/ -v`
- [ ] Coverage is 80%+: `pytest tests/ --cov=src/vibeterminal`
- [ ] No console.log/print statements
- [ ] No hardcoded values/magic numbers
- [ ] Type hints present
- [ ] Docstrings for public functions
- [ ] Tests are isolated (no shared state)
- [ ] Test names are descriptive

### Adding New Feature

1. [ ] Write tests first (TDD)
2. [ ] Write implementation to pass tests
3. [ ] Add edge case tests
4. [ ] Add error handling tests
5. [ ] Run full test suite
6. [ ] Verify 80%+ coverage
7. [ ] Update documentation

### Code Review for Tests

- [ ] Tests are focused (one behavior each)
- [ ] Test names are clear
- [ ] No redundant tests
- [ ] No flaky tests (timeouts)
- [ ] Proper error assertions
- [ ] Good use of fixtures
- [ ] No over-mocking
- [ ] Coverage improved or maintained

## Summary

Good tests are:
- **Fast**: Run in milliseconds
- **Isolated**: No dependencies on other tests
- **Repeatable**: Same result every time
- **Self-checking**: No manual verification needed
- **Timely**: Written with the code
- **Clear**: Easy to understand purpose
- **Comprehensive**: Cover normal + edge + error cases
