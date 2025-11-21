#!/usr/bin/env python3
"""
LM Studio Integration Test Script

This script tests integration between ValueCell and LM Studio.
It verifies that the LM Studio provider is properly configured and
can successfully make API calls to a local LM Studio server.

Usage:
    uv run python examples/lmstudio/test_integration.py

Prerequisites:
    1. LM Studio running locally on http://127.0.0.1:1234/v1
    2. A model loaded in LM Studio
    3. LM_STUDIO_BASE_URL and LM_STUDIO_API_KEY configured in .env
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the project root to Python path before other imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root / "python"))

import httpx
from loguru import logger
from valuecell.config.manager import get_config_manager
from valuecell.adapters.models.factory import get_model, get_model_provider
from valuecell.config.loader import load_agent_config


async def test_lmstudio_connection():
    """Test basic connection to LM Studio server."""
    logger.info("Testing LM Studio connection...")
    
    try:
        # Get configuration from environment
        base_url = os.getenv("LM_STUDIO_BASE_URL", "http://127.0.0.1:1234/v1")
        api_key = os.getenv("LM_STUDIO_API_KEY", "lm-studio-local")
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Test models endpoint
            response = await client.get(
                f"{base_url}/models",
                headers={"Authorization": f"Bearer {api_key}"}
            )
            response.raise_for_status()
            
            models_data = response.json()
            logger.info("✅ LM Studio server is accessible")
            logger.info(f"Available models: {len(models_data.get('data', []))}")
            
            return True
            
    except Exception as e:
        logger.error(f"❌ Failed to connect to LM Studio: {e}")
        return False


async def test_provider_configuration():
    """Test ValueCell LM Studio provider configuration."""
    logger.info("Testing ValueCell LM Studio provider configuration...")
    
    try:
        # Get config manager
        config_manager = get_config_manager()
        
        # Check if LM Studio provider is available
        if "lmstudio" not in config_manager._providers:
            logger.error("❌ LM Studio provider not registered")
            return False
            
        # Get LM Studio provider
        provider = get_model_provider("lmstudio")
        if provider is None:
            logger.error("❌ Failed to get LM Studio provider")
            return False
            
        logger.info("✅ LM Studio provider is properly configured")
        logger.info(f"Provider name: {provider.__class__.__name__}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Provider configuration test failed: {e}")
        return False


async def test_model_inference():
    """Test actual model inference through ValueCell."""
    logger.info("Testing model inference through ValueCell...")
    
    try:
        # Get LM Studio model
        model = get_model("lmstudio", "local-model")
        if model is None:
            logger.error("❌ Failed to get LM Studio model")
            return False
            
        # Test simple completion
        response = await model.acomplete(
            prompt="Was ist ValueCell? Antworte in einem Satz.",
            temperature=0.7,
            max_tokens=100
        )
        
        if response and response.text:
            logger.info("✅ Model inference successful")
            logger.info(f"Response: {response.text[:100]}...")
            return True
        else:
            logger.error("❌ Empty response from model")
            return False
            
    except Exception as e:
        logger.error(f"❌ Model inference test failed: {e}")
        return False


async def test_agent_configuration():
    """Test agent configuration with LM Studio."""
    logger.info("Testing agent configuration with LM Studio...")
    
    try:
        # Load research agent configuration
        config = load_agent_config("research_agent")
        
        # Check if LM Studio can be configured
        if "models" in config and "primary" in config["models"]:
            logger.info("✅ Research agent configuration loaded")
            
            # Test environment override
            os.environ["RESEARCH_AGENT_PROVIDER"] = "lmstudio"
            os.environ["RESEARCH_AGENT_MODEL_ID"] = "local-model"
            
            logger.info("✅ Agent environment overrides configured")
            return True
        else:
            logger.error("❌ Invalid agent configuration")
            return False
            
    except Exception as e:
        logger.error(f"❌ Agent configuration test failed: {e}")
        return False


async def main():
    """Run all LM Studio integration tests."""
    logger.info("🚀 Starting LM Studio Integration Tests")
    logger.info("=" * 50)
    
    # Check environment variables
    required_env_vars = ["LM_STUDIO_BASE_URL", "LM_STUDIO_API_KEY"]
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    
    if missing_vars:
        logger.error(f"❌ Missing environment variables: {missing_vars}")
        logger.error("Please set these in your .env file")
        return False
    
    # Run tests
    tests = [
        ("Connection Test", test_lmstudio_connection),
        ("Provider Configuration", test_provider_configuration),
        ("Model Inference", test_model_inference),
        ("Agent Configuration", test_agent_configuration),
    ]
    
    results = []
    for test_name, test_func in tests:
        logger.info(f"\n🧪 Running {test_name}...")
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info("\n" + "=" * 50)
    logger.info("📊 Test Results Summary:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"  {status} {test_name}")
        if result:
            passed += 1
    
    logger.info(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        logger.info("🎉 All tests passed! LM Studio is ready to use with ValueCell.")
        return True
    else:
        logger.error("💥 Some tests failed. Check the configuration and try again.")
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)