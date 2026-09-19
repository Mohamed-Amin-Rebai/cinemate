from google.adk.runners import Runner

from app.agents.root_agent import root_agent
from app.adk.session import session_service


APP_NAME = "cinemate"


runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service,
)