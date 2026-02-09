# Contributing to Shaper-AI

Thanks for your interest in contributing! Here's how to get started.

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/<your-username>/shaper-ai.git
   cd shaper-ai
   ```
3. Set up the environment following the [README](README.md)

## Development Setup

```bash
# Clone with TripoSR
git clone --recursive https://github.com/<your-username>/shaper-ai.git
cd shaper-ai

# Create a virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install git+https://github.com/tatsy/torchmcubes.git
pip install -r requirements.txt

# Copy environment config
cp .env.example .env
# Edit .env with your API keys

# Run the server
uvicorn api.main:app --reload --port 8000
```

## How to Contribute

### Reporting Bugs

Open an [issue](https://github.com/osallak/shaper-ai/issues) with:
- Steps to reproduce
- Expected vs actual behavior
- Environment details (OS, Python version, CPU/GPU)

### Suggesting Features

Open an issue with the `enhancement` label describing:
- The use case
- Proposed solution
- Alternatives considered

### Submitting Code

1. Create a feature branch from `main`:
   ```bash
   git checkout -b feature/your-feature
   ```
2. Make your changes
3. Test locally (run the server, try the examples)
4. Commit with clear messages:
   ```bash
   git commit -m "feat: add OBJ export support"
   ```
5. Push and open a Pull Request

### Commit Message Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation
- `refactor:` code change that neither fixes a bug nor adds a feature
- `chore:` maintenance tasks

## Project Structure

```
shaper-ai/
├── api/          # FastAPI server and endpoints
├── pipeline/     # Core ML pipeline (image → mesh → points)
├── TripoSR/      # TripoSR model (vendored dependency)
├── examples/     # HTML demos and JS client library
└── requirements.txt
```

## Areas for Contribution

- **New image generators** — Add support for Stable Diffusion, Flux, etc.
- **Export formats** — USDZ, FBX, STL
- **Performance** — GPU optimization, caching, async generation
- **Frontend** — React/Vue components, npm package for the client
- **Documentation** — Tutorials, API docs, video guides

## Code Style

- Python: Follow PEP 8
- JavaScript: ES6+, no build step required for examples
- Docstrings on all public functions

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
