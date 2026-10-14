# Tests

The initial suite verifies repository-level contracts without third-party packages. Hardware, Matter, model, dataset, and Small LLM tests will be added only when their implementation phase begins.

The future Pi integration suite is documented under [rpi5/tests/](../rpi5/tests/README.md). That directory has no test code yet and is not currently discovered by the root checker or CI. Future implementation must explicitly connect its test discovery; existing passing tests are not proof of Pi or hardware execution.

Run with the canonical interpreter when available:

```powershell
& C:\gonogo-aihome\.conda\python.exe -m unittest discover -s C:\gonogo-aihome\tests -p "test_*.py"
```
