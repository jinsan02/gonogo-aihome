# Tests

The initial suite verifies repository-level contracts without third-party packages. Hardware, Matter, model, dataset, and Small LLM tests will be added only when their implementation phase begins.

Run with the canonical interpreter when available:

```powershell
& C:\gonogo-aihome\.conda\python.exe -m unittest discover -s C:\gonogo-aihome\tests -p "test_*.py"
```
