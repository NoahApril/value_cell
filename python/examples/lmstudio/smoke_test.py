#!/usr/bin/env python3
"""
LM Studio Smoke Test

Quick test to verify LM Studio API is working independently of ValueCell.
This helps isolate issues between ValueCell configuration and LM Studio setup.

Usage:
    uv run python examples/lmstudio/smoke_test.py
"""

import asyncio
import httpx
import os
import sys
from loguru import logger


async def smoke_test():
    """Basic smoke test for LM Studio API."""
    
    # Configuration
    base_url = os.getenv("LM_STUDIO_BASE_URL", "http://127.0.0.1:1234/v1")
    api_key = os.getenv("LM_STUDIO_API_KEY", "lm-studio-local")
    
    logger.info(f"🔥 Testing LM Studio at: {base_url}")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Test 1: List models
            logger.info("1️⃣ Testing models endpoint...")
            response = await client.get(
                f"{base_url}/models",
                headers={"Authorization": f"Bearer {api_key}"}
            )
            
            if response.status_code == 200:
                models = response.json()
                logger.info(f"✅ Found {len(models.get('data', []))} models")
                for model in models.get('data', [])[:3]:  # Show first 3
                    logger.info(f"   - {model.get('id', 'unknown')}")
            else:
                logger.error(f"❌ Models endpoint failed: {response.status_code}")
                return False
            
            # Test 2: Simple completion
            logger.info("2️⃣ Testing chat completion...")
            completion_response = await client.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "local-model",
                    "messages": [
                        {"role": "user", "content": "Sag 'Hallo Welt' auf Deutsch."}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 50
                }
            )
            
            if completion_response.status_code == 200:
                completion = completion_response.json()
                message = completion.get('choices', [{}])[0].get('message', {}).get('content', '')
                logger.info(f"✅ Completion successful: {message}")
            else:
                logger.error(f"❌ Completion failed: {completion_response.status_code}")
                logger.error(f"Response: {completion_response.text}")
                return False
            
            logger.info("🎉 Smoke test passed! LM Studio is working correctly.")
            return True
            
    except httpx.ConnectError:
        logger.error("❌ Cannot connect to LM Studio. Is it running?")
        logger.error(f"   Expected URL: {base_url}")
        return False
    except Exception as e:
        logger.error(f"❌ Smoke test failed: {e}")
        return False


if __name__ == "__main__":
    success = asyncio.run(smoke_test())
    sys.exit(0 if success else 1)