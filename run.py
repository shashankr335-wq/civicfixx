#!/usr/bin/env python3
"""
CivicFix - Startup Runner
Agentic Civic-Problem Reporting Platform orchestrated by AWS Strands Agents SDK
"""

import os
import sys
import uvicorn
from backend.config import settings
from backend.storage import get_storage

def print_banner():
    storage = get_storage()
    mode = storage.get_mode_name()

    banner = f"""
======================================================================
  CIVICFIX - AGENTIC CIVIC-PROBLEM REPORTING PLATFORM
  "Turn real-world problems into trackable action."
======================================================================
  [x] Agent Orchestrator: AWS Strands Agents SDK
  [x] Storage Engine:    {mode}
  [x] Gemini Configured: {settings.has_gemini_key}
  [x] Demo Mode Active:  {settings.DEMO_MODE}
  [x] Server Endpoint:   http://{settings.HOST}:{settings.PORT}
======================================================================
    """
    print(banner)

def main():
    print_banner()
    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=False,
        log_level="info"
    )

if __name__ == "__main__":
    main()
