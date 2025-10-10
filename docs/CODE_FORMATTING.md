# 🎨 Code Formatting Guide

This project uses automated code formatting to maintain consistent code style.

## 🔧 Tools Used

- **Black**: Python code formatter (PEP 8 compliant)
- **isort**: Import statement organizer
- **Flake8**: Code linting and style checking

## 🚀 Quick Format (Local)

```bash
# Format all code at once
./scripts/format-code.sh

# Or run individually:
black intelligence-layer/
isort intelligence-layer/
flake8 intelligence-layer/
```

## 🤖 Automated Formatting

### GitHub Actions
- **CI Pipeline**: Checks formatting on every push/PR
- **Auto-format Job**: Automatically formats code on master branch pushes
- **Non-blocking**: Build continues even with formatting issues (with warnings)

### What Happens:
1. Code formatting is checked during CI
2. If issues are found, warnings are displayed
3. On master branch pushes, code is auto-formatted and committed
4. Developers get clear feedback on formatting issues

## 📋 Formatting Standards

### Black Settings
- Line length: 100 characters
- String quote style: Double quotes preferred
- Target Python version: 3.11+

### isort Settings
- Import sections: stdlib, third-party, local
- Multi-line imports: Vertical hanging indent
- Force single line imports: False

### Flake8 Settings
- Max line length: 100 characters
- Ignore: E203 (whitespace before ':')
- Exclude: `__pycache__`, `*.pyc`

## 🛠️ IDE Setup

### VS Code
```json
{
    "python.formatting.provider": "black",
    "python.formatting.blackArgs": ["--line-length=100"],
    "python.sortImports.args": ["--profile=black"],
    "editor.formatOnSave": true
}
```

### PyCharm
1. Install Black plugin
2. Set line length to 100
3. Enable format on save

## 🔍 Common Issues

### "Code would be reformatted" Error
```bash
# Fix by running:
black intelligence-layer/
```

### Import Order Issues
```bash
# Fix by running:
isort intelligence-layer/
```

### Line Too Long
- Black automatically wraps lines at 100 characters
- For comments/strings, manually break them

## 📝 Pre-commit Hook (Optional)

```bash
# Install pre-commit
pip install pre-commit

# Create .pre-commit-config.yaml (already exists)
# Install hooks
pre-commit install

# Now formatting runs automatically on each commit
```

## 🎯 Benefits

- ✅ Consistent code style across the project
- ✅ Reduced code review time (no style discussions)
- ✅ Automatic formatting on save
- ✅ Better readability and maintainability
- ✅ PEP 8 compliance

## 🚨 Troubleshooting

### Format Script Not Working
```bash
chmod +x scripts/format-code.sh
```

### Black Not Installed
```bash
pip install black isort flake8
```

### CI Failing on Formatting
1. Run `./scripts/format-code.sh` locally
2. Commit and push the formatted code
3. CI will pass on next run

---

**💡 Pro Tip**: Set up your IDE to format on save to avoid formatting issues entirely!