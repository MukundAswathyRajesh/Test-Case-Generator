from fastapi.responses import HTMLResponse, PlainTextResponse

def getWelcome():
    html_content = """
    <html>
        <head>
            <title>Welcome to the TCAssitant BOT API</title>
        </head>
        <body>
            <h1>Welcome to the TCAssitant BOT API</h1>
            <p>Navigate to <a href="/docs">/docs</a> for more API details.</p>
        </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=200)
