# LM Studio Examples

This directory contains example scripts for testing and using LM Studio with ValueCell.

## Files

### `test_integration.py`
A comprehensive integration test script that verifies:
- LM Studio server connectivity
- ValueCell provider configuration
- Model inference through ValueCell
- Agent configuration with LM Studio

## Usage

1. **Start LM Studio**:
   ```bash
   # Start LM Studio and load a model
   # Start the local server on port 1234
   ```

2. **Configure Environment**:
   ```bash
   # Add to your .env file
   LM_STUDIO_BASE_URL=http://127.0.0.1:1234/v1
   LM_STUDIO_API_KEY=lm-studio-local
   PRIMARY_PROVIDER=lmstudio
   ```

3. **Run the Test**:
   ```bash
   cd /path/to/valuecell
   uv run python python/examples/lmstudio/test_integration.py
   ```

## Expected Output

```
🚀 Starting LM Studio Integration Tests
==================================================

🧪 Running Connection Test...
✅ LM Studio server is accessible
Available models: 1

🧪 Running Provider Configuration...
✅ LM Studio provider is properly configured
Provider name: OpenAICompatibleProvider

🧪 Running Model Inference...
✅ Model inference successful
Response: ValueCell ist eine Community-Plattform für finanzielle Anwendungen...

🧪 Running Agent Configuration...
✅ Research agent configuration loaded
✅ Agent environment overrides configured

==================================================
📊 Test Results Summary:
  ✅ PASS Connection Test
  ✅ PASS Provider Configuration
  ✅ PASS Model Inference
  ✅ PASS Agent Configuration

Overall: 4/4 tests passed
🎉 All tests passed! LM Studio is ready to use with ValueCell.
```

## Troubleshooting

If tests fail, check:
1. LM Studio is running and accessible at `http://127.0.0.1:1234`
2. A model is loaded in LM Studio
3. Environment variables are set correctly
4. ValueCell dependencies are installed (`uv sync`)