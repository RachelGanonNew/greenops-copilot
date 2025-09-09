""
API router for GreenOps Copilot
"""
from fastapi import APIRouter
from . import auth, github, slack, analysis, webhooks

router = APIRouter()

# Include all API routers
router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(github.router, prefix="/github", tags=["GitHub"])
router.include_router(slack.router, prefix="/slack", tags=["Slack"])
router.include_router(analysis.router, prefix="/analysis", tags=["Analysis"])
router.include_router(webhooks.router, prefix="/webhooks", tags=["Webhooks"])
