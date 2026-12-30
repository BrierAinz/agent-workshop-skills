# Contributing

Use a clean Python 3.11 virtual environment. From the project root run

```sh
python -m pip install -r requirements.txt
python -B -m unittest -v
```

Test both the expected action and a condition that should stop it. Use temporary directories for example data.
Use original or licensed fixtures and document their origin. Run the demo in both README versions. Include actual output and platform limitations in your pull request.
