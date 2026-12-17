from backend.commands.command_router import CommandRouter

router = CommandRouter()

commands = [
    "play Python tutorials",
    "play a video about artificial intelligence",
    "search YouTube for machine learning",
    "find the official Python website",
    "open the official GitHub website",
    "search Google for free Python courses",
]

for command in commands:
    print("\nYOU:", command)
    response = router.process_command(
        command,
        speak_response=False
    )
    print("PARTH:", response)